import flask
from flask import Flask, request, send_file, render_template
import requests
from pathlib import Path
import os
from flask import stream_with_context

app = Flask(
    __name__,
    template_folder="./templates",
    static_folder="./",
    static_url_path="",
)
requests.get(
    "https://hackatime.hackclub.com/api/v1/my/heartbeats",
    headers={
      "Authorization": "Bearer YOUR_SECRET_TOKEN"
    },
    params={
      "start_time": "",
      "end_time": ""
    }
)


def getProjects(username: str):
    response = requests.get(
        f"https://hackatime.hackclub.com/api/v1/users/{username}/projects/details",
        params={
            "projects": "",
            "since": "",
            "until": "",
            "until_date": "",
            "start": "",
            "end": "",
            "start_date": "",
            "end_date": ""
        }
    )
    return response.json()



@app.route("/")
def index():
    return send_file(os.path.join("index.html"))

@app.route('/<username>/projects', methods = ['GET', 'POST'])
def user(username):
    if request.method == 'POST':
        data = request.form # a multidict containing POST data
        apikey = data['apikey']
        username = data['username']
        projects = getProjects(username)
        projecturls = []
        projectnames = []
        times = []
        for project in projects.get('projects'):
            if project.get('repo_url'):
                time = int(project['total_seconds']) / 3600
                if project['repo_url'] in projecturls:
                    i = projecturls.index(project['repo_url'])
                    times[i] += time
                else:
                    projecturls.append(project['repo_url'])
                    projectnames.append(project['name'])
                    times.append(time)
        return render_template('projects.html', projects=projectnames, times=times)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
