import SpotifyReader as SR
import YTMReader as YTR
import YTMSongAdder as YTSA
import DataProcessor as DP


def main():

    url = input("Enter Home Playlist URL: ")
    sr = SR.SpotifyReader(url)
    ytr = YTR.YTMReader()

    sr.open_web(True)

    home_df = sr.text_reader()
    destination_df = ytr.save_liked_songs()

    dp = DP.DataProcessor(homedataframe=home_df, destinationdataframe=destination_df)
    needed_songs = dp.get_songs_to_add()

    ytsa = YTSA.YTMSongAdder()
    ytsa.search(Manual=False)

    print("complete")


if __name__ == "__main__":
    main()
