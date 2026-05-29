import os
from datetime import date
from enum import Enum
from io import BytesIO
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import StreamingResponse
from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlmodel import Column, Field, Session, SQLModel, create_engine, select
from weasyprint import HTML

## Initiate application
app = FastAPI(title="Setlist Manager")

## Initiate database
DATABASE_URL = "postgresql://user:password@localhost:5432/setlist_db"
engine = create_engine(DATABASE_URL, echo=False)


def get_db_session():
    with Session(engine) as session:
        yield session


## Database models
class UserRole(str, Enum):
    admin = "admin"
    band_member = "band_member"


class User(SQLModel, table=True):
    # ID optional for in-memory usage
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str
    role: UserRole
    password_hash: str


class Tuning(str, Enum):
    standard = "standard"
    drop_d = "drop_d"
    drop_c = "drop_c"
    drop_f = "drop_f"
    half_step_down = "half_step_down"
    open_g = "open_g"


class Tempo(str, Enum):
    doom = "doom"
    mid_tempo = "mid_tempo"
    up_tempo = "up_tempo"


class InstrumentRequirement(str, Enum):
    guitar = "guitar"
    bass = "bass"
    keyboard = "keyboard"
    drums = "drums"
    vocals = "vocals"


class Song(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    duration: int
    album_id: Optional[int] = Field(default=None, foreign_key="album.id")
    tuning: Tuning
    tempo: Tempo
    instrument_requirements: list[str] = Field(sa_column=Column(ARRAY(String)))
    tags: list[str] = Field(sa_column=Column(ARRAY(String)))


class Album(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str


class SongTagEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    song_id: int = Field(foreign_key="song.id")
    tag_id: int = Field(foreign_key="tag.id")


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None


class Setlist(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    concert_name: str
    concert_date: date
    time_requirement: int  # in seconds
    status: str


class SetlistEntry(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    song_id: int = Field(foreign_key="song.id")
    setlist_id: int = Field(foreign_key="setlist.id")
    order: int


## Payload validation schemas
class SongCreateRequest(BaseModel):
    title: str
    duration: int
    album_id: Optional[int] = None
    tuning: Tuning
    tempo: Tempo
    instrument_requirements: List[str]
    tags: List[str]  # Plain text shorthand array tags
    tag_ids: List[int] = []  # Explicit IDs mapping back to master Tag records


class SetlistSavePayload(BaseModel):
    concert_name: str
    concert_date: date
    time_requirement_seconds: int
    status: str  # "draft" or "finalized"
    song_ids: List[int]  # Complete list containing all ordered song tracks


## Type definitions to use in the telemetry calculations, to avoid "any"
class DramaturgySummary(BaseModel):
    doom_songs: int
    mid_tempo_songs: int
    up_tempo_songs: int


class TelemetryMetrics(BaseModel):
    total_song_duration_seconds: int
    total_estimated_runtime_seconds: int
    time_requirement_seconds: int
    remaining_seconds: int
    instrument_changes: int
    dramaturgy_summary: DramaturgySummary


class SetlistTelemetryResponse(BaseModel):
    is_valid: bool
    critical_errors: List[str]
    warnings: List[str]
    metrics: TelemetryMetrics  # No more 'Any'! Explicitly typed.


# Telemetry calculation and validation/warning function
def compute_live_setlist_telemetry(
    chosen_songs: List[Song], time_requirement_seconds: int
) -> SetlistTelemetryResponse:
    """
    Calculates operational metrics, gear transition parameters, and pacing configurations.
    Returns a strongly-typed SetlistTelemetryResponse object ensuring 100% type safety.
    """

    # Input validation: Check for empty setlist and non-positive time requirements before any calculations
    if time_requirement_seconds <= 0:
        return SetlistTelemetryResponse(
            is_valid=False,
            critical_errors=[
                "Invalid configuration: Time requirement must be a positive integer greater than zero."
            ],
            warnings=[],
            metrics=TelemetryMetrics(
                total_song_duration_seconds=0,
                total_estimated_runtime_seconds=0,
                time_requirement_seconds=max(0, time_requirement_seconds),
                remaining_seconds=0,
                instrument_changes=0,
                dramaturgy_summary=DramaturgySummary(
                    doom_songs=0, mid_tempo_songs=0, up_tempo_songs=0
                ),
            ),
        )

    if not chosen_songs:
        return SetlistTelemetryResponse(
            is_valid=False,
            critical_errors=[
                "Setlist sequence is empty. You must add at least one song."
            ],
            warnings=[],
            metrics=TelemetryMetrics(
                total_song_duration_seconds=0,
                total_estimated_runtime_seconds=0,
                time_requirement_seconds=time_requirement_seconds,
                remaining_seconds=time_requirement_seconds,
                instrument_changes=0,
                dramaturgy_summary=DramaturgySummary(
                    doom_songs=0, mid_tempo_songs=0, up_tempo_songs=0
                ),
            ),
        )

    # Compile all metrics
    total_song_duration = sum(
        max(0, individual_song.duration) for individual_song in chosen_songs
    )

    # Live performance spacing rules: 30-second transition buffer between songs - assumption
    total_gaps_count = len(chosen_songs) - 1
    fixed_pause_overhead_seconds = total_gaps_count * 30
    total_estimated_runtime = total_song_duration + fixed_pause_overhead_seconds

    remaining_seconds = time_requirement_seconds - total_estimated_runtime

    # Calculate equipment adjustments and compile pacing metrics
    instrument_changes = 0
    doom_count = 0
    mid_tempo_count = 0
    up_tempo_count = 0

    for index, individual_song in enumerate(chosen_songs):
        # Sort out track pacing allocations
        if individual_song.tempo == Tempo.doom:
            doom_count += 1
        elif individual_song.tempo == Tempo.mid_tempo:
            mid_tempo_count += 1
        elif individual_song.tempo == Tempo.up_tempo:
            up_tempo_count += 1

        # Evaluate modification between consecutive songs
        if index < len(chosen_songs) - 1:
            next_song = chosen_songs[index + 1]

            current_instruments = individual_song.instrument_requirements or []
            next_instruments = next_song.instrument_requirements or []

            tuning_has_changed = individual_song.tuning != next_song.tuning
            instruments_have_changed = current_instruments != next_instruments

            if tuning_has_changed or instruments_have_changed:
                instrument_changes += 1

    # Dramaturgy summary compilation for UI display and pacing analysis
    resolved_dramaturgy = DramaturgySummary(
        doom_songs=doom_count,
        mid_tempo_songs=mid_tempo_count,
        up_tempo_songs=up_tempo_count,
    )

    calculated_metrics = TelemetryMetrics(
        total_song_duration_seconds=total_song_duration,
        total_estimated_runtime_seconds=total_estimated_runtime,
        time_requirement_seconds=time_requirement_seconds,
        remaining_seconds=remaining_seconds,
        instrument_changes=instrument_changes,
        dramaturgy_summary=resolved_dramaturgy,
    )

    # Metric validation and warning logic: Apply hard filters first, then conditional warnings based on the calculated metrics
    is_valid = True
    critical_errors = []
    warnings = []

    # Playing time constraint
    if remaining_seconds < -60:
        is_valid = False
        critical_errors.append(
            f"Hard Overrun Limit Violated: Total runtime ({total_estimated_runtime}s) "
            f"exceeds the venue ceiling requirement ({time_requirement_seconds}s) by more than 1 minute."
        )

    # Instrument/tuning change constraint
    if instrument_changes > 2:
        is_valid = False
        critical_errors.append(
            f"Logistical Limit Violated: Sequence demands {instrument_changes} instrument/tuning modifications. "
            f"The maximum allowed changes per setlist to maintain show pacing is 2."
        )

    # Warnings
    if is_valid and (0 <= remaining_seconds <= 120):
        warnings.append(
            "Optimal set pacing achieved: Total live performance runtime hits within 2 minutes of the target venue window."
        )
    elif is_valid and (remaining_seconds > 300):
        warnings.append(
            f"Setlist runtime is heavily under schedule. You have {round(remaining_seconds / 60, 1)} "
            f"minutes of empty stage time remaining."
        )

    if instrument_changes == 2:
        warnings.append(
            "Logistical Warning: Instrument changes are at the maximum safety threshold limit of 2."
        )

    # Final response for the UI to consume with full type safety and structured data for display and further processing
    return SetlistTelemetryResponse(
        is_valid=is_valid,
        critical_errors=critical_errors,
        warnings=warnings,
        metrics=calculated_metrics,
    )


## API endpoints
@app.post("/songs/", status_code=status.HTTP_201_CREATED)
def create_song(payload: SongCreateRequest, session: Session = Depends(get_db_session)):
    """
    Creates a song and automatically creates missing Tags
    in the master table before generating junction records.
    """
    # 1. Instantiate the Song asset
    new_song = Song(
        title=payload.title,
        duration=payload.duration,
        album_id=payload.album_id,
        tuning=payload.tuning,
        tempo=payload.tempo,
        instrument_requirements=payload.instrument_requirements,
        tags=payload.tags,  # Storing the plain string arrays in the Postgres ARRAY column
    )
    session.add(new_song)
    session.commit()
    session.refresh(new_song)

    # 2. Automated "Find or Create" logic for normalization tags
    for tag_name in payload.tags:
        clean_name = tag_name.strip().lower()
        if not clean_name:
            continue

        # Check if tag already exists in the master list
        tag_statement = select(Tag).where(Tag.name == clean_name)
        existing_tag = session.exec(tag_statement).first()

        if existing_tag:
            target_tag = existing_tag
        else:
            # Create it on the fly if it doesn't exist yet
            target_tag = Tag(
                name=clean_name,
                description=f"Automatically created during song creation.",
            )
            session.add(target_tag)
            session.commit()
            session.refresh(target_tag)

        # Link the song to the master tag via the junction table
        junction_entry = SongTagEntry(song_id=new_song.id, tag_id=target_tag.id)
        session.add(junction_entry)

    session.commit()
    return new_song


@app.post("/setlists/save-setlist", status_code=status.HTTP_201_CREATED)
def save_complete_setlist_sequence(
    payload: SetlistSavePayload, session: Session = Depends(get_db_session)
):
    """
    Saves or overwrites a setlist track sequence using atomic transactions.
    Supports saving sequences as a 'draft' or 'finalized' state.
    """
    # 1. Fetch or initialize the target Setlist record
    statement = select(Setlist).where(
        Setlist.concert_name == payload.concert_name,
        Setlist.concert_date == payload.concert_date,
    )
    existing_setlist = session.exec(statement).first()

    if existing_setlist:
        setlist_record = existing_setlist
        setlist_record.time_requirement = payload.time_requirement_seconds
        setlist_record.status = payload.status
    else:
        setlist_record = Setlist(
            concert_name=payload.concert_name,
            concert_date=payload.concert_date,
            time_requirement=payload.time_requirement_seconds,
            status=payload.status,
        )

    session.add(setlist_record)
    session.commit()
    session.refresh(setlist_record)

    # 2. Clear out any previous sequence assignments to overwrite safely
    clear_statement = select(SetlistEntry).where(
        SetlistEntry.setlist_id == setlist_record.id
    )
    old_entries = session.exec(clear_statement).all()
    for entry in old_entries:
        session.delete(entry)
    session.commit()

    # 3. Verify IDs and rebuild sequential index rows
    resolved_songs_list = []
    for position_index, requested_song_id in enumerate(payload.song_ids, start=1):
        song_record = session.get(Song, requested_song_id)
        if not song_record:
            session.rollback()
            raise HTTPException(
                status_code=422,
                detail=f"Song ID {requested_song_id} missing from catalog.",
            )

        new_sequence_entry = SetlistEntry(
            setlist_id=setlist_record.id, song_id=song_record.id, order=position_index
        )
        session.add(new_sequence_entry)
        resolved_songs_list.append(song_record)

    session.commit()

    # 4. Compute telemetry calculations on the fly
    telemetry = compute_live_setlist_telemetry(
        resolved_songs_list, setlist_record.time_requirement
    )

    return {
        "status": "success",
        "setlist_id": setlist_record.id,
        "current_status": setlist_record.status,
        "telemetry": telemetry,
    }


# Triggered from UI before saving the setlist to provide instant feedback on the proposed sequence without committing to the database. (Data consistency)
@app.post("/setlists/{setlist_id}/validate")
def validate_proposed_sequence(
    setlist_id: int,
    payload: dict,  # Structure context: {"song_ids": [1, 4, 2]}
    session: Session = Depends(get_db_session),
):
    """Provides instant calculations for a proposed sequence list before saving."""
    target_setlist = session.get(Setlist, setlist_id)
    if not target_setlist:
        raise HTTPException(
            status_code=404, detail="Target setlist metadata record missing."
        )

    requested_song_ids = payload.get("song_ids", [])
    resolved_songs_sequence = []

    for individual_song_id in requested_song_ids:
        verified_song_record = session.get(Song, individual_song_id)
        if not verified_song_record:
            raise HTTPException(
                status_code=422, detail=f"Song ID {individual_song_id} not found."
            )
        resolved_songs_sequence.append(verified_song_record)

    return compute_live_setlist_telemetry(
        resolved_songs_sequence, target_setlist.time_requirement
    )


@app.get("/meta/filter-options")
def get_ui_filter_options(session: Session = Depends(get_db_session)):
    """
    Returns lists of all existing tags, albums, tunings, tempos, and instruments
    to populate frontend dropdown list filters.
    """
    all_tags = session.exec(select(Tag.name)).all()
    all_albums = session.exec(select(Album)).all()

    available_tunings = [tuning.value for tuning in Tuning]
    available_tempos = [tempo.value for tempo in Tempo]
    available_instrument_requirements = [
        instrument.value for instrument in InstrumentRequirement
    ]

    return {
        "tags": all_tags,
        "albums": [{"id": album.id, "name": album.name} for album in all_albums],
        "tunings": available_tunings,
        "tempos": available_tempos,
        "instruments": available_instrument_requirements,  # Expose to UI elements layout
    }


@app.get("/songs/search")
def search_and_filter_songs(
    tempo: Optional[Tempo] = None,
    tuning: Optional[Tuning] = None,
    album_id: Optional[int] = None,
    tag: Optional[str] = None,
    instrument: Optional[InstrumentRequirement] = None,  # Add this query parameter
    session: Session = Depends(get_db_session),
):
    """
    Dynamically filters the song catalog by combining options like tempo,
    tuning, album_id, junction-mapped tags, and/or instrument requirements.
    """
    query = select(Song)

    # 1. Handle Junction Join conditionally if filtering by a structural Tag
    if tag:
        clean_tag = tag.strip().lower()
        query = (
            query.join(SongTagEntry, Song.id == SongTagEntry.song_id)
            .join(Tag, Tag.id == SongTagEntry.tag_id)
            .where(Tag.name == clean_tag)
        )

    # 2. Append standard column conditions dynamically if provided
    if tempo:
        query = query.where(Song.tempo == tempo)
    if tuning:
        query = query.where(Song.tuning == tuning)
    if album_id:
        query = query.where(Song.album_id == album_id)

    # 3. Handle PostgreSQL Array Containment for Instrument Requirements
    if instrument:
        # The .contains([value]) translates directly to the SQL array operator: @> ARRAY['value']
        query = query.where(Song.instrument_requirements.contains([instrument.value]))

    filtered_results = session.exec(query).all()
    return filtered_results


# Generate PDF File Output
TEMPLATE_DIR = os.path.join(os.getcwd(), "templates")
template_loader = FileSystemLoader(searchpath=TEMPLATE_DIR)
jinja_env = Environment(loader=template_loader)


@app.get("/setlists/{setlist_id}/export-pdf")
def export_setlist_to_printable_pdf(
    setlist_id: int, session: Session = Depends(get_db_session)
):
    """
    Fetches setlist metrics, retrieves the external HTML template file,
    renders it with data variables, and compiles a streaming downloadable PDF.
    """
    target_setlist = session.get(Setlist, setlist_id)
    if not target_setlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The requested setlist schedule profile does not exist.",
        )

    statement = (
        select(Song)
        .join(SetlistEntry, Song.id == SetlistEntry.song_id)
        .where(SetlistEntry.setlist_id == setlist_id)
        .order_by(SetlistEntry.order)
    )
    ordered_songs = session.exec(statement).all()

    telemetry_summary = compute_live_setlist_telemetry(
        ordered_songs, target_setlist.time_requirement
    )

    # 2. Fetch the clean, isolated external file
    try:
        # Since the loader is targeted at the "templates/" folder, just reference the file directly
        template = jinja_env.get_template("setlist_print.html")
        rendered_html_content = template.render(
            setlist=target_setlist, songs=ordered_songs, telemetry=telemetry_summary
        )
    except Exception as template_error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed loading external file template: {str(template_error)}",
        )

    # 3. Generate PDF out of memory stream
    pdf_buffer = BytesIO()
    try:
        HTML(string=rendered_html_content).write_pdf(target=pdf_buffer)
        pdf_buffer.seek(0)
    except Exception as pdf_engine_error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"PDF compiler crashed during engine processing: {str(pdf_engine_error)}",
        )

    safe_filename = (
        f"setlist_{target_setlist.concert_name.replace(' ', '_').lower()}.pdf"
    )

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={safe_filename}"},
    )
