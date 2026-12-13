#!/usr/bin/env python3
"""Updates the numbers inside light_mode.svg / dark_mode.svg.

Environment variables:
  ACCESS_TOKEN  GitHub personal access token (scopes: repo, read:user, read:org)
  USER_NAME     your GitHub username
  BIRTHDAY      optional, YYYY-MM-DD, used for the "Uptime" line
  UPTIME_DETAIL optional: "full" (default: years, months, days), "months" or "years".
"""
import calendar
import datetime
import hashlib
import os
import re
import sys

import requests

LINE_W = 58  # keep in sync with tools/build.py
LEFT_W = 36  # keep in sync with tools/build.py
RIGHT_W = LINE_W - LEFT_W - 3
API = "https://api.github.com/graphql"
USER_NAME = os.environ["USER_NAME"]
HEADERS = {"Authorization": f"bearer {os.environ['ACCESS_TOKEN']}"}
SVGS = ["light_mode.svg", "dark_mode.svg"]
CACHE_FILE = os.path.join("cache", hashlib.sha256(USER_NAME.encode()).hexdigest() + ".txt")


def gql(query, variables):
    r = requests.post(API, json={"query": query, "variables": variables}, headers=HEADERS, timeout=60)
    if r.status_code != 200:
        sys.exit(f"GitHub API error {r.status_code}: {r.text}")
    data = r.json()
    if "errors" in data:
        sys.exit(f"GraphQL error: {data['errors']}")
    return data["data"]


def user_info():
    q = """query($login: String!) { user(login: $login) {
        id createdAt followers { totalCount }
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, REPOSITORY]) { totalCount }
    } }"""
    return gql(q, {"login": USER_NAME})["user"]


def repos_and_stars():
    q = """query($login: String!, $cursor: String) { user(login: $login) {
        repositories(first: 100, after: $cursor, ownerAffiliations: [OWNER]) {
          totalCount pageInfo { hasNextPage endCursor } nodes { stargazerCount } } } }"""
    count, stars, cursor = 0, 0, None
    while True:
        page = gql(q, {"login": USER_NAME, "cursor": cursor})["user"]["repositories"]
        count = page["totalCount"]
        stars += sum(n["stargazerCount"] for n in page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            return count, stars
        cursor = page["pageInfo"]["endCursor"]


def total_commits(created_at):
    q = """query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
        contributionsCollection(from: $from, to: $to) { totalCommitContributions } } }"""
    start = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    now = datetime.datetime.now(datetime.timezone.utc)
    total = 0
    for year in range(start.year, now.year + 1):
        v = {"login": USER_NAME, "from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"}
        total += gql(q, v)["user"]["contributionsCollection"]["totalCommitContributions"]
    return total


def list_repos():
    q = """query($login: String!, $cursor: String) { user(login: $login) {
        repositories(first: 60, after: $cursor, ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]) {
          pageInfo { hasNextPage endCursor }
          nodes { nameWithOwner defaultBranchRef { target { ... on Commit { history { totalCount } } } } }
        } } }"""
    repos, cursor = [], None
    while True:
        page = gql(q, {"login": USER_NAME, "cursor": cursor})["user"]["repositories"]
        for n in page["nodes"]:
            if n["defaultBranchRef"]:
                repos.append((n["nameWithOwner"], n["defaultBranchRef"]["target"]["history"]["totalCount"]))
        if not page["pageInfo"]["hasNextPage"]:
            return repos
        cursor = page["pageInfo"]["endCursor"]


def repo_loc(name_with_owner, user_id):
    """Additions/deletions of my own commits on the default branch."""
    q = """query($owner: String!, $name: String!, $cursor: String) { repository(owner: $owner, name: $name) {
        defaultBranchRef { target { ... on Commit { history(first: 100, after: $cursor) {
          pageInfo { hasNextPage endCursor }
          nodes { additions deletions author { user { id } } } } } } } } }"""
    owner, name = name_with_owner.split("/")
    add = dele = mine = 0
    cursor = None
    while True:
        h = gql(q, {"owner": owner, "name": name, "cursor": cursor})["repository"]["defaultBranchRef"]["target"]["history"]
        for c in h["nodes"]:
            if c["author"]["user"] and c["author"]["user"]["id"] == user_id:
                add += c["additions"]
                dele += c["deletions"]
                mine += 1
        if not h["pageInfo"]["hasNextPage"]:
            return mine, add, dele
        cursor = h["pageInfo"]["endCursor"]


def lines_of_code(user_id):
    cache = {}
    if os.path.exists(CACHE_FILE):
        for line in open(CACHE_FILE).read().splitlines():
            h, total, mine, a, d = line.split()
            cache[h] = (int(total), int(mine), int(a), int(d))
    new_cache, add, dele = {}, 0, 0
    for name, total in list_repos():
        h = hashlib.sha256(name.encode()).hexdigest()
        if h in cache and cache[h][0] == total:
            _, mine, a, d = cache[h]
        else:
            mine, a, d = repo_loc(name, user_id)
        new_cache[h] = (total, mine, a, d)
        add += a
        dele += d
    os.makedirs("cache", exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        for h, (total, mine, a, d) in new_cache.items():
            f.write(f"{h} {total} {mine} {a} {d}\n")
    return add, dele


def uptime(birth, today, detail="full"):
    years, months, days = today.year - birth.year, today.month - birth.month, today.day - birth.day
    if days < 0:
        months -= 1
        py, pm = (today.year, today.month - 1) if today.month > 1 else (today.year - 1, 12)
        days += calendar.monthrange(py, pm)[1]
    if months < 0:
        years -= 1
        months += 12
    p = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    if detail == "years":
        return p(years, "year")
    if detail == "months":
        return f"{p(years, 'year')}, {p(months, 'month')}"
    return f"{p(years, 'year')}, {p(months, 'month')}, {p(days, 'day')}"


def leader(n):
    if n <= 2:
        return " " * max(n, 1)
    return " " + "." * (n - 2) + " "


def set_tspan(svg, tid, text):
    pat = rf'(<tspan[^>]*\bid="{tid}"[^>]*>)(.*?)(</tspan>)'
    return re.sub(pat, lambda m: m.group(1) + text + m.group(3), svg, count=1, flags=re.S)


def set_line(svg, key, tid, value):
    """'. key: ..... value' line (the leading '. ' counts toward the width)."""
    svg = set_tspan(svg, tid, value)
    return set_tspan(svg, tid + "_dots", leader(LINE_W - 2 - len(key) - 1 - len(value)))


def main():
    info = user_info()
    repos, stars = repos_and_stars()
    s = {
        "repos": f"{repos:,}",
        "contrib": f"{info['repositoriesContributedTo']['totalCount']:,}",
        "stars": f"{stars:,}",
        "commits": f"{total_commits(info['createdAt']):,}",
        "followers": f"{info['followers']['totalCount']:,}",
    }
    add, dele = lines_of_code(info["id"])
    loc, add_s, del_s = f"{add - dele:,}", f"{add:,}", f"{dele:,}"
    loc_len = len(f"{loc} ( {add_s}++, {del_s}-- )")

    birthday = os.environ.get("BIRTHDAY")
    detail = os.environ.get("UPTIME_DETAIL") or "full"
    age = uptime(datetime.date.fromisoformat(birthday), datetime.date.today(), detail) if birthday else None

    for path in SVGS:
        svg = open(path, encoding="utf-8").read()
        if age:
            svg = set_line(svg, "Uptime", "age", age)
        # Repos {Contributed} | Stars
        svg = set_tspan(svg, "repo_data", s["repos"])
        svg = set_tspan(svg, "contrib_data", s["contrib"])
        svg = set_tspan(svg, "star_data", s["stars"])
        svg = set_tspan(svg, "repo_data_dots", leader(LEFT_W - 24 - len(s["repos"]) - len(s["contrib"])))
        svg = set_tspan(svg, "star_data_dots", leader(RIGHT_W - 6 - len(s["stars"])))
        # Commits | Followers
        svg = set_tspan(svg, "commit_data", s["commits"])
        svg = set_tspan(svg, "follower_data", s["followers"])
        svg = set_tspan(svg, "commit_data_dots", leader(LEFT_W - 10 - len(s["commits"])))
        svg = set_tspan(svg, "follower_data_dots", leader(RIGHT_W - 10 - len(s["followers"])))
        # Lines of code
        svg = set_tspan(svg, "loc_data", loc)
        svg = set_tspan(svg, "loc_add", add_s)
        svg = set_tspan(svg, "loc_del", del_s)
        svg = set_tspan(svg, "loc_data_dots", leader(LINE_W - 2 - len("Lines of Code on GitHub") - 1 - loc_len))
        open(path, "w", encoding="utf-8").write(svg)
    print("Updated:", s, loc, add_s, del_s, age)


if __name__ == "__main__":
    main()
