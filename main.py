import flask
from flask import Flask, request, send_file
import requests
from pathlib import Path
import os
from flask import stream_with_context

app = Flask(
    __name__,
    template_folder="./templates",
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
        return projects


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
