import pandas as pd
import os
import shutil
import re
from ytmusicapi import YTMusic
from ytmusicapi.models.content.enums import LikeStatus
from thefuzz import fuzz, process, utils

temp_dir = r"temp\NeededSongs.csv"
needed_songs_df = pd.read_csv(temp_dir)
yt = YTMusic()


def strip_brackets_for_search(s: str) -> str:
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", s)
    s = re.split(r"\s+-\s+", s, maxsplit=1)[0]
    return re.sub(r"\s+", " ", s).strip()


i = 0
for row in needed_songs_df.itertuples():

    i += 1
    title = strip_brackets_for_search(row.Title)

    artists = re.split(r"[,]\s*", row.Artist)

    print(f"\n{row.Title} :: {artists[0]}")
    search_results = yt.search(
        limit=10,
        query=f"{title} {artists[0]}",
        ignore_spelling=True,
    )

    titles = [item["title"] for item in search_results if "title" in item]

    title_match_result = process.extractBests(
        row.Title, dict(enumerate(titles)), scorer=fuzz.ratio, limit=3, score_cutoff=48
    )
    if not title_match_result:
        print("&&&& EMPTY LIST &&&&")
        # add to manual list
        continue

    search_artists = []
    i3 = None
    for match, score, index in title_match_result:
        print(index)
        temp_artist = [
            artist["name"] for artist in search_results[index].get("artists", [])
        ]

        search_artists.append(temp_artist)

        if not temp_artist:
            i3 = index

    artists_match_result = process.extractBests(
        row.Artist,
        search_artists,
        scorer=fuzz.token_sort_ratio,
        limit=3,
        score_cutoff=48,
    )
    print(search_artists)
    print(title_match_result)
    if i3 is not None:
        print(search_results[i3])

    if i == 1:
        break
