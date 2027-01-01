# Hackatime Commit Visualizer

A simple tool to show time spent per commit on hackatime linked Repos.

A small Flask app that compares Hackatime project activity with a Git repository’s commit history. It fetches project information from the Hackatime API, clones the project repository, and calculates tracked time between commits.

## How it works

Enter a Hackatime username to view projects with repository URLs. Select a project to see its commits, and the Hackatime time associated with each interval, including time since the most recent commit.

The app uses Hackatime’s API and Git commit timestamps. It requieres your hackatime-profile and linked git repositories to be public.

## Screenshots

![Project screenshot](demo/main.png)
![Project screenshot](demo/projects.png)
![Project screenshot](demo/project.png)

## Self Host

### Dependencies

- Python 3 with:
  - Flask
  - Requests
  - GitPython
  - memory-tempfile
- git

### Executing the local server

1. Start the Flask server:

   ```bash
   python main.py
   ```

    This runs the built in Flask development Server, never expose it to the public internet as it is. Refer to [deploying](https://flask.palletsprojects.com/en/stable/deploying/) for more information.
2. Open [http://localhost:5000](http://localhost:5000) in your browser.
