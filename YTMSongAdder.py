import os
import shutil
import time
from ytmusicapi import YTMusic
from ytmusicapi.models.content.enums import LikeStatus
import pandas as pd
import re
import MatchingLogic as ml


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
        self.matching = ml.MatchingLogic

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

    def strip_brackets_for_matching(self, s: str) -> str:
        clean = re.sub(
            r"[(\[](?:feat|ft\.|with )[^)\]]*[)\]]|\s-\s[^-]*remaster[^-]*$",
            "",
            s,
            flags=re.I,
        ).strip()
        return clean

    def strip_brackets_for_search(self, s: str) -> str:
        s = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", s)
        s = re.split(r"\s+-\s+", s, maxsplit=1)[0]
        return re.sub(r"\s+", " ", s).strip()

    def search(self, Manual: bool, add_to_likes: bool = True):

        if Manual is True:
            df = self.manual_songs_df
        else:
            df = self.needed_songs_df

        manual_songs_list = []

        matching_video_ids: list = self.matching(df=df).get_best_matches()

        if matching_video_ids is not None:

            for id in matching_video_ids:

                if add_to_likes:
                    print("### TITLE MATCHES ###")
                    self.add_to_YT_likes(id)

                else:
                    print("### TITLE MATCHES ###\n")
                    self.add_to_YT_playlist()

        old_manual_songs_df = pd.read_csv(r"temp\ManuallyAdd.csv")
        self.manual_songs_df = pd.DataFrame(
            manual_songs_list, columns=["Title", "Artist"]
        )
        self.manual_songs_df = pd.concat(
            [old_manual_songs_df, self.manual_songs_df], ignore_index=True
        ).drop_duplicates()
        self.manual_songs_df.to_csv(r"temp\ManuallyAdd.csv")

    def add_to_YT_likes(self, id: str):

        try:
            self.yt.rate_song(id, LikeStatus.LIKE)
            print("song added")
        except Exception as e:
            print(f"song not added: {e}")
            return False

    def add_to_YT_playlist(self):
        try:
            self.yt.add_playlist_items("placeholder")
            print("song added")
        except Exception as e:
            print(f"song not added: {e}")
            return False
