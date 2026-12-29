import pandas as pd
import os
import shutil
import re
from ytmusicapi import YTMusic
from ytmusicapi.models.content.enums import LikeStatus
from thefuzz import fuzz, process, utils


class MatchingLogic:

    def __init__(self, df) -> None:
        self.needed_songs_df = df
        self.yt = YTMusic()
        self.manual_song_list = []
        self.video_id_list = []
        pass

    def strip_brackets_for_search(self, s: str) -> str:
        s = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", s)
        s = re.split(r"\s+-\s+", s, maxsplit=1)[0]
        return re.sub(r"\s+", " ", s).strip()

    def get_best_matches(self):

        for row in self.needed_songs_df.itertuples():

            title = self.strip_brackets_for_search(row.Title)

            artists = re.split(r"[,]\s*", row.Artist)

            print(f"\n{row.Title} :: {artists[0]}")

            search_results = self.yt.search(
                limit=10,
                query=f"{title} {artists[0]}",
                ignore_spelling=True,
            )

            titles = {
                n: r["title"] for n, r in enumerate(search_results) if "title" in r
            }

            title_match_result: list = process.extractBests(
                row.Title, titles, scorer=fuzz.partial_ratio, limit=3, score_cutoff=48
            )

            if not title_match_result:

                self.manual_song_list.append({"Title": row.Title, "Artist": row.Artist})
                continue

            search_artists: dict = {}
            for match, score, index in title_match_result:

                temp_artist = [
                    artist["name"]
                    for artist in search_results[index].get("artists", [])
                ]

                if temp_artist:
                    search_artists[index] = ", ".join(temp_artist)

            artists_match_result = process.extractBests(
                row.Artist,
                search_artists,
                scorer=fuzz.token_set_ratio,
                limit=3,
                score_cutoff=48,
            )

            artist_scores = {
                index: score for match, score, index in artists_match_result
            }
            print(search_artists)

            max_score = 0
            max_song = {}
            for match, score, index in title_match_result:

                artist_score = int(artist_scores.get(index, 0))

                if max_score < (score * 0.6) + (artist_score * 0.4):
                    max_score = (score * 0.6) + (artist_score * 0.4)
                    max_song = search_results[index]
                print(f"{match} :: title={score} artist={artist_score}")

            if max_score > 48:
                try:
                    self.video_id_list.append(max_song["videoId"])
                except:
                    self.manual_song_list.append({"Title": title, "Artist": artists})
            else:
                self.manual_song_list.append({"Title": title, "Artist": artists})

        old_manual_songs_df = pd.read_csv(r"temp\ManuallyAdd.csv")

        manual_songs_df = pd.DataFrame(
            self.manual_song_list, columns=["Title", "Artist"]
        )

        manual_songs_df = pd.concat(
            [old_manual_songs_df, manual_songs_df], ignore_index=True
        ).drop_duplicates()
        manual_songs_df.to_csv(r"temp\ManuallyAdd.csv")

        return self.video_id_list

        # TESTING LOGIC
        # print(f"{max_score} :: {max_song.get("title")} :: {max_song.get("artists")} :: {max_song.get("videoId")})"
