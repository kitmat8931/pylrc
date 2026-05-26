import gi
import time
import threading
import requests

gi.require_version("Playerctl", "2.0")
from gi.repository import Playerctl, GLib


playing = threading.Event()
playing.set()

def deformat_time(t: str) -> int:
    minutes = int(t.split(":")[0])
    seconds = int(t.split(":")[1])
    deformatted = (minutes * 60) + seconds
    return deformatted

def listener():
    manager = Playerctl.PlayerManager()

    for player_name in manager.props.player_names:
        if player_name.name == "spotify":
            player = Playerctl.Player.new_from_name(player_name)
            break

    def on_play(*args):
        playing.set()

    def on_pause(*args):
        playing.clear()
        with open("updating_lyric.txt", "w") as f:
            f.write("")
        
    player.connect("playback-status::playing", on_play)
    player.connect("playback-status::paused", on_pause)

    loop = GLib.MainLoop()
    loop.run()

def main():
    manager = Playerctl.PlayerManager()
    player = None

    past_title     = None
    past_exception = None
    past_lyric     = None
    current_lyric  = None
    synced_lyrics  = {}

    while True:
        time.sleep(0.25)
        playing.wait()
        for player_name in manager.props.player_names:
            if player_name.name == "spotify":
                player = Playerctl.Player.new_from_name(player_name)
                break

        # Wait for spotify to open
        if player == None:
            continue

        current_song = {
            "title": player.get_title(),
            "album": player.get_album(),
            "artist": player.get_artist(),
            "elapsed": int(player.get_position() / 1000000),
            "duration": int(int(player.print_metadata_prop("mpris:length")) / 1000000),
        }

        if current_song["title"] == '':
            continue

        if current_song["title"] != past_title:
            get_lyrics = requests.get("https://lrclib.net/api/get", params={
                "track_name": current_song["title"],
                "artist_name": current_song["artist"],
                "album_name": current_song["album"],
                "duration": current_song["duration"]
            }).json()
            print("Sent api get request")
            past_title = current_song["title"]
        
            try:
                lyrics = get_lyrics["syncedLyrics"]
                past_exception = None
        
            except KeyError as e:
                print("Lyrics not found")
                with open("log.txt", "a") as f:
                    f.write(f"{time.ctime()}: {e} - ")
                    f.write(f"{get_lyrics["message"]} {get_lyrics["statusCode"]}\n")
                print()
                continue

        try:
            if lyrics == None:
                raise Exception(f"Synced lyrics not available: [{current_song["title"]} - {current_song["artist"]}]")
            split_lyrics = lyrics.split("[")[1:]
            synced_lyrics = {}
            for lyric in split_lyrics:
                split_time = lyric[0:-1].split("]")[0].split(".")[0]
                try:
                    split_lyric = lyric[0:-1].split("]")[1].strip()
                except IndexError:
                    split_lyric = " "
                synced_lyrics[f"{split_time}"] = f"{split_lyric}"

                if current_song["elapsed"] >= deformat_time(split_time):
                    current_lyric = synced_lyrics[f"{split_time}"]

            if current_lyric != past_lyric:
                print(current_lyric)
                past_lyric = current_lyric

                with open("updating_lyric.txt", "w") as f:
                    f.write(f"{current_lyric}")

        except Exception as e:
            if past_exception != f"{e}":
                print(e)
                # print(get_lyrics)
                with open("log.txt", "a") as f:
                    f.write(f"{time.ctime()}: {e}\n")
                with open("updating_lyric.txt", "w") as f:
                    f.write("")
            past_exception = f"{e}"


if __name__ == "__main__":
    t = threading.Thread(target=listener, daemon=True)
    t.start()
    main()