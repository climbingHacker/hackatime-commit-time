import flask
from flask import Flask, request, send_file, render_template
import requests
from pathlib import Path
import os
from flask import stream_with_context
from git import Repo
import shutil
from memory_tempfile import MemoryTempfile
import random
import string
import threading

app = Flask(
    __name__,
    template_folder="./templates",
    static_folder="./",
    static_url_path="/static/",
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

def getProject(username: str, project_name: str):
    response = requests.get(
        f"https://hackatime.hackclub.com/api/v1/users/{username}/project/{project_name}",
        params={
            "start": "",
            "end": "",
            "start_date": "",
            "end_date": ""
        }
    )
    return response.json()

def getHeartbeats(apikey: str, start_time="", end_time=""):
    response = requests.get(
        "https://hackatime.hackclub.com/api/v1/my/heartbeats",
        headers={
        "Authorization": f"Bearer {apikey}"
        },
        params={
            "start_time": start_time,
            "end_time": end_time
        }
    )
    return response.json()

def getHeartbeatspan(username: str, project="", start_time="", end_time=""):
    response = requests.get(
        f"https://hackatime.hackclub.com/api/v1/users/{username}/heartbeats/spans",
        params={
            "start_date": start_time,
            "end_date": end_time,
            "project": "",
            "filter_by_project": project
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
        # apikey = data['apikey']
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
    return render_template('projects.html', projects=projectnames, times=times, username=username)

@app.route('/<username>/<project>', methods = ['GET', 'POST'])
def project(username, project):
    def getTime(currentCommit, previousCommit, n, times):
        heartbeatspans = getHeartbeatspan(username, projects, prev_commit, current_commit)
        for heartbeat in heartbeatspans['spans']:
            times[n] += heartbeat['duration'] / 3600
    data = request.form
    project = getProject(username, project)
    # heartbeats = getHeartbeats(data['apikey'], project['first_heartbeat'], project['last_heartbeat'])
    # heartbeatspan = getHeartbeatspan(username, project['name'], project['first_heartbeat'], project['last_heartbeat'])
    repo_url = project['repo_url']
    projects = project['name']
    for userproject in getProjects(username)['projects']:
        if userproject['repo_url'] == repo_url:
            projects = ''.join([projects, ',', userproject['name'] ])
    mt = MemoryTempfile()
    tmpdir = mt.gettempdir() + "/" +  ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    os.makedirs(tmpdir) # dir is deleted at end of function
    repo = Repo.clone_from(repo_url, tmpdir, bare=True, filter="tree:0",)
    commits = list(repo.iter_commits())
    prev_commit = project['first_heartbeat']
    committimes = []
    times = [0] * len(commits)  
    ids = [""] * len(commits) 
    msgs = []
    threads = []
    for n in range(len(commits)):
    #for commit in reversed(commits):
        commit = commits[-(n + 1)]
        committime = {
            'commit': commit.hexsha[:6],
            'time': 0
        }
        
        current_commit = commit.authored_datetime.isoformat()
        thread = threading.Thread(target=getTime, args=(current_commit, prev_commit, n, times))
        thread.start()
        threads.append(thread)
        ids[n] = (committime['commit'])
        prev_commit = current_commit
        # committimes.append(committime)
        msg = commit.message
        msg = "".join(msg.splitlines())
        msg = msg.strip()
        msgs.append(msg)
    for thread in threads:
        thread.join()
    committime = {
        'commit': "working",
        'time': 0
    }
    heartbeatspans = getHeartbeatspan(username, project['name'], prev_commit, project['last_heartbeat'])
    for heartbeat in heartbeatspans['spans']:
        committime['time'] += heartbeat['duration'] / 3600
    # committimes.append(committime)
    times.append(committime['time'])
    ids.append(committime['commit'])
    msgs.append("Time spend since last commit")
    shutil.rmtree(tmpdir) # delete tmpdir
    return render_template("project.html", project=project, commits=ids, msgs=msgs, times=times)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
