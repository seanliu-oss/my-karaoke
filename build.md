Build a web based karaoke system

# User experiences
* Preferably built with a python web framework
* Assuming the application will run on windows OS
* When application starts, it will run a browser defaulting to preinstalled Edge, connection to the backend server, default to port 28080.
* The home page / should have look like where ![main.png](main.png), 
  * there are two main panes
  * the left pane displays a QR code showing the URL to search and add songs to queue, the bottom left pane displays current songs in queue. The currently playing song will be highlighted
  * Right pane plays song with video, and video control for previous song, pause and next song
* When a user use a phone to scan the QR code, it's take to the search page with path /search which looks like this ![search.png](search.png)
  * There is a text field to input search text. A search button is next to it
  * Once the user clicks on it, the application will search youtube with yt-dlp, the search results will show below as a grid
    * Each song will show the youtube album for the result and an "Add" button
    * Once the user clicks the "Add" button, 
      * a call to backend url /add is made with the youtube URL
      * the backend will search /songs direction and find if it was downloaded before
        * If it already exists the song will be added to the queue
        * If it doesn't exist yet, the backend will download the youtube video, and write an accompanying metadata file. It also will write the same metadata to a sqlite database for faster query. Once it's downloaded it will be added to the queue
        * The queue changes will be reflected on the main home page
* once the queue is not empty the video pane on home page will start playing the video
* The user interface should be modern and beautiful


The system must be testable
* write test cases to test aspects such as video playing, searching and queuing
