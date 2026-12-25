import os
import shutil
import time
from ytmusicapi import YTMusic
from ytmusicapi.models.content.enums import LikeStatus
import pandas as pd
import re


class YTMSongAdder:

    def __init__(
        self,
        profile_dir="browser.json",
        temp_dir=r"temp\NeededSongs.csv",
        manual_dir=r"temp\ManuallyAdd.csv",
    ):
        self.profile_path: str = os.path.abspath(profile_dir)
        self.temp_dir: str = temp_dir
        self.yt = YTMusic(profile_dir)

        self.needed_songs_df = pd.read_csv(temp_dir)
        self.manual_songs_df = pd.read_csv(manual_dir)

    def retry_if_none(self, func, retries=3, delay=1):
        for _ in range(retries):
            try:
                value = func()
                if value:
                    return value
            except Exception as e:
                print(e)
            time.sleep(delay)
        return None

    def strip_brackets(self, s: str) -> str:
        clean = re.sub(
            r"[(\[](?:feat|ft\.|with )[^)\]]*[)\]]|\s-\s[^-]*remaster[^-]*$",
            "",
            s,
            flags=re.I,
        ).strip()
        return clean

    def search(self, Manual: bool, add_to_likes: bool = True):

        if Manual is True:
            df = self.manual_songs_df
        else:
            df = self.needed_songs_df

        search_func = self.yt.search
        manual_songs_list = []

        for row in df.itertuples():
            title = self.strip_brackets(row.Title)
            artist = row.Artist
            print(f"{title} :: {artist}")

            results = self.retry_if_none(
                lambda: search_func(
                    limit=3, query=f"{title} {artist}", ignore_spelling=False
                )
            )
            if results is None:
                manual_songs_list.append(title)
                continue

            i = next(
                (
                    index
                    for index, d in enumerate(results)
                    if d.get("videoType") == "MUSIC_VIDEO_TYPE_ATV"
                ),
                8,
            )

            if i > 3:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_OMV"
                    ),
                    9,
                )
            if i > 3:
                i = next(
                    (
                        index
                        for index, d in enumerate(results)
                        if d.get("videoType") == "MUSIC_VIDEO_TYPE_UGC"
                    ),
                    0,
                )

            match = bool(
                re.search(
                    re.escape(title),
                    results[i]["title"],
                    re.IGNORECASE,
                )
            )
            try:
                if match and add_to_likes:
                    print("### TITLE MATCHES ###\n")
                    self.add_to_YT_likes(str(results[i]["videoId"]))

                elif match:
                    print("### TITLE MATCHES ###\n")
                    self.add_to_YT_playlist()

                else:
                    manual_songs_list.append({"Title": title, "Artist": artist})
                    print([r["title"] for r in results])
                    print(i)
                    print("@@@ TITLE DOES NOT MATCH @@@\n")

                    continue

            except Exception as e:
                print(f"\n{results[0]["title"]} !NO ID FOUND @@@@@@@@@@@@@@!")

        self.manual_songs_df = pd.DataFrame(
            manual_songs_list, columns=["Title", "Artist"]
        ).drop_duplicates()
        self.manual_songs_df.to_csv(r"temp\ManuallyAdd.csv")

    def add_to_YT_likes(self, id: str):

        try:
            self.yt.rate_song(id, LikeStatus.LIKE)
            print("song added")
        except Exception as e:
            print(f"song not added: {e!r}")
            return False

    def add_to_YT_playlist(self):
        try:
            self.yt.add_playlist_items("placeholder")
            print("song added")
        except Exception as e:
            print(f"song not added: {e!r}")
            return False
