--
# SETLIST MANAGER SOLUTION DESIGN
Mustafa Kursun


### **Step 1: Clarify Requirements**
Project: Design a "Setlist Management" application to help bands create and manage their setlists for concerts. Bands receive requirements for concert time from event organizers, who are out of the scope of the application. Bands must organize their setlists in a way that will not exceed the given time and maximum with 2 changes in tuning or instruments. Maximum allowed exceeding time is 1 minute. The pauses between songs and announcements should also be taken into consideration. So the playing time in total should be approximately less than 2 minutes to the given time. The songs will be filtered and added to setlists. The band does the planning currently manually.

Functional requirements:
  * Setlists will be unique to each concert and cannot be reused for others. Concerts will be maintained in setlists.
  * Setlists will show in the creation process the playing time and how far it is beyond the given concert time requirements.
  * Songs could be filtered based on tags.
  * Songs could be dropped or added based on certain criteria:
    * Instrument requirements (Drop C, Drop A or Drop F)
    * Tempo (song type: Doom, Mid, Up-Tempo)
    * Album/release
    * Song characteristics (tags)
    * Backline requirements (tags)
  * The application should help to create a balanced setlist by providing suggestions based on the selected songs and their characteristics. (Doom Songs, Mid-Tempo Songs, Up-Tempo Songs)
  * The list could contain maximum two instrument changes. Therefore, the application should provide warnings if the number of changes in instrumental requirements and tuning exceeds the limit.
  * Setlists must be exportable as PDF for printing.
  * Setlists must be fetchable for other concerts for reference.

  Technical requirements:
  * Coarse-grained domain model with a focus on the main entities: Song, Setlist, SetlistEntry, Concert, Album, Tag. (One Storyline, no special cases)
  * Use transactions for operations that involve multiple steps (e.g., creating a setlist, adding songs to a setlist).

  Flow:
  Event Organiser -> Band: Time requirement for the concert (e.g., 45 minutes (2700 seconds))

  Band Member Y -> Setlist Application: Add song to the song catalog (all in catalog for songs).
  Band Member Y -> Setlist Application: Add song tags (tempo, tuning, characters).
  Band Together -> Setlist Application: Create a setlist for the concert x. Choose criteria (tuning, instruments max. two changes).
  Band Together -> Setlist Application: Filter songs based on characteristics.
  Band Together -> Setlist Application: Add or drop songs based on criteria.
  Band Together -> Setlist Application: Order songs in the setlist.
  Setlist Application: Show the total playing time and how far it is beyond the given concert time requirements.
  Setlist Application: Show warning if playing time exceeds the given concert time requirements by more than 1 minute.
  Band Together -> Setlist Application: Edit the setlist until the final version is created.
  Band Together -> Setlist Application: Save the finalized setlist for concert x.
  Band Together -> Setlist Application: Export the finalized setlist for concert x as PDF for printing.
  Band Together -> Setlist Application: Fetch the finalized setlist for concert x for reference for other concerts.  

Notes:
* Backline and equipment do not need to be maintained, as they are guided from the instrument set (e.g. DROPPED-A)
guided from the instrument set (e.g. DROPPED-A)

### **Step 2: Design Domain Model**
Entities:
  -- Fields are by default required if no default value is provided.--
  * User
    * id: int (unique identifier) - int for simplicity, alternative: UUIDs
    * name: String
    * email: String
    * role: String (e.g., "admin", "band_member")
    * passwordHash: String
  * Song
    * id: int (unique identifier)
    * title: String
    * duration: Int (duration in seconds)
    * album: String<Album>
    * tuning: String
    * tempo: String
    * instrumentRequirements: List<String>
    * tags: List<String>
  * Album
    * id: int (unique identifier)
    * name: String
    * releaseDate: Date
  * Setlist (set list stored as a single record and songs are linked via a join table (SetlistEntry))
    * id: int (unique identifier)
    * concertName: String
    * concertDate: Date
    * timeRequirement: Duration
    * status: String (e.g., "draft", "finalized")
  * SetlistEntry (join entity for Song and Setlist - many-to-many relationship with additional fields for order, difficult to manage order in a field in Setlist, so we use a join table)
    * id: int (unique identifier)
    * song: Song
    * setlist: Setlist
    * order: Int
  * SongTagEntry (join entity for Song and Tag - many-to-many relationship)
    * id: int (unique identifier)
    * song: Song
    * tag: Tag
  * Tag
    * id: int (unique identifier)
    * name: String
    * description: String

Relationships:
  * A Song can have multiple Tags.
  * A Setlist can have multiple Songs.
  * A Tag can be associated with multiple Songs.
  * A Song can be associated with multiple Setlists.

Business Rules:
  * The total duration of the songs in a Setlist should not exceed the concert time requirement by more than 1 minute (recommended -2 minutes).
  * A Setlist can have a maximum of two instrument changes.
  * Songs can be filtered based on their tags and characteristics.
  * Setlists must be unique to each concert.
  * Setlist time must be calculated on the fly.
  * Setlist instrument changes must be calculated on the fly.
  * Setlists must be stored and exportable as PDF for printing.
  * Instrument changes are determined by: change in tuning or change in instrumentRequirements.
  * Filtering:
    * tempo, tuning, album — filtered via direct WHERE clauses
    * tags — filtered via song_tag junction table
    * instrument requirements — filtered via PostgreSQL array containment operator
  
### **Step 3: Components**
- Web UI (Basic JS)
  - UI Components:
    - Login/Register Page
    - Song Catalog Page (with song creation and editing features)
      - Song Detail Page (for viewing and editing song details)
    - Song Creation Page (with fields for title, duration, album, tuning, tempo, instrument requirements, and tags)
      Pre-defined Inputs:
      - tempo — Doom, Mid-Tempo, Up-Tempo. Fixed by the requirements.
      - tuning — Drop-C, Drop-A, Drop-F. Fixed by the requirements.
      - instrumentRequirements — Guitar, Bass, Keyboard, etc.
    - Setlist Creation Page (with song filtering, adding/removing songs, ordering, time calculation, dramaturgy summary on the fly with selected tempos - Doom Songs, Mid-Tempo Songs, Up-Tempo Songs -, and warnings)
    - Setlist Browsing Page (for browsing existing setlists for different concerts)
      - Setlist Detail Page (for viewing setlist details and exporting as PDF)
- RDS Database (PostgreSQL)
- Python Fast API Back-end (with PDF generator libraries: jinja2, WeasyPrint)
- Authentication with JWT
Optional:
- Object storage (for phase 2)

### **Step 4: Design Data Flow**
1. Song creation:
  * User logs into the application.
  * User selects "Create Song" and inputs song details (title, duration, album, tuning, tempo, tags).
  * User saves the song, which is stored in the song catalog in the database.
2. Song browsing and filtering:
  * User logs into the application.
  * User selects "Browse Song Catalog" and is presented with a list of songs.
  * User applies filters based on tags, tempo, tuning, or album.
3. Editing song details:
  * User logs into the application.
  * User selects "Browse Song Catalog" and is presented with a list of songs.
  * User selects a song to view its details.
  * User edits the song details and saves the changes, which are updated in the database and reflected in any setlists that include the song.
4. Setlist creation:
  * User logs into the application.
  * User selects "Create New Setlist" and inputs setlist details (setlist name, concert name, concert date, time requirement in seconds).
  * User can filter songs in a field based on tags and characteristics. (search bar with filters)
  * User adds songs to the setlist and orders them.
  * The application calculates the total duration of the setlist and compares it to the concert time requirement, showing the remaining time or warning if it exceeds the limit, and the instrument changes.
  * User can edit the setlist until they are satisfied with the final version.
  * User saves the finalized setlist for the concert.
  * User can export the setlist as a PDF for printing.
5. Setlist browsing:
  * User logs into the application.
  * User selects "View Setlists" and is presented with a list of existing setlists for different concerts.
  * User can view details of each setlist, including the songs included, total duration, and instrument changes.


### **Step 5: Design Events**
1. UI Triggers:
  * "Login" button click -> triggers user authentication flow.
  * "Logout" button click -> triggers user logout flow.
  * "Register" button click -> triggers user registration flow.
  * "Create Song" button click -> triggers song creation flow. Creates and stores song in song catalog.
  * "Add Song Tags" in field -> triggers adding existing tags to the song or creating new tags.
  * "Browse Song Catalog" button click -> triggers fetching and displaying the song catalog with filtering.
  * "Edit Song Details" button click -> triggers fetching song details, displaying them in an editable form, and saving changes to the database.
  * "Delete Song" button click -> triggers deletion of the selected song from the database.
  * "Create New Setlist" button click -> triggers setlist creation flow.
  * "Filter Songs" input change -> triggers song filtering based on tags.
  * "Add Song to Setlist" list selection -> triggers adding the selected song to the setlist and recalculating total duration and instrument changes.
  * "Order Songs" drag-and-drop -> triggers reordering of songs in the setlist.
  * "Save Setlist" button click -> triggers saving of the finalized setlist and validations (duration and instrument change).
  * "Export as PDF" button click -> triggers PDF generation of the setlist.
  * "View Setlists" button click -> triggers fetching and displaying existing setlists for different concerts.
  * "View Setlist Details" button click -> triggers fetching and displaying details of the selected setlist, including songs, total duration, and instrument changes.
  * "Edit Setlist" button click -> triggers editing flow for the selected setlist, allowing changes to songs, order, and revalidations.
  * "Delete Setlist" button click -> triggers deletion of the selected setlist from the database.

2. Warnings:
  * If total duration exceeds concert time requirement by more than 1 minute -> show warning message "Playing time exceeds the given concert time requirements by more than 1 minute. Please adjust your setlist." (show recommended: less than 2 minutes to the given time, considering the rest time for pauses and announcements).
  * If instrument changes exceed the limit of 2 -> show warning message "Your setlist exceeds the maximum allowed instrument changes. Please adjust your setlist."
  * If no songs are added to the setlist -> show warning message "Your setlist is empty. Please add songs to your setlist."
  * If a song is added that does not meet the selected criteria -> show warning message "The song you added does not meet the selected criteria. Please choose a different song."

  ### **Step 6: UML Diagrams**
  Diagram 1: Entity Relationship Diagram — domain model
  Diagram 2: Sequence Diagram — setlist creation flow
  Diagram 3: Wireframe — setlist creation interface showing time calculation and warnings

### **Step 7: Trade-offs**
  Duration calculation: On the fly, as stored durations for setlists can be stale in the database.
  PDF generation: Jinja2 for templates; WeasyPrint for conversion. On-the-fly. Storing documents is not necessary.
  Row ids: Using integers for simplicity, but UUIDs could be considered for better scalability and uniqueness across distributed systems.
  Endpoint hit for validation (setlists/{setlist_id}/validate): Validation before storing the data, as storing invalid data and then validating it would require rolling back transactions, which can be more complex to manage.

  MVP Decisions (features below can be considered for future implementation):
  - Exclude bulk song uploads for albums or releases.
  - Exclude album management.
  - Exclude object storage for generated PDF files.
  - Exclude saving song details as snapshots in settlists (this will be required for future changes in song details that are already in setlists)
  - Handle user management with basic authentication and role-based access control (admin, band_member).
  - Exclude smarter tempo (dramaturgy) suggestions.
  - Exclude smarter song selection based on event characteristics or availability. Handle with manual selection from the song catalog with search functionality.
  - Tempo, tuning, and instrument requirement values are managed from predefined classes.
  - Exclude special cases like extra backline requirements or special equipment needs.
