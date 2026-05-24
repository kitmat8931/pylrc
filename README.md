# pylrc

Displays synced lyrics for the currently playing Spotify track as an eww widget. Lyrics are fetched from [LRCLIB](https://lrclib.net) and updated in real time. Playback pause clears the widget automatically.

## Preview

![Preview of eww widget displaying lyrics on desktop](preview.gif)

## eww config

Add to your `eww.yuck`:

```lisp
(defpoll lyrics :interval "250ms" `cat /path/to/pylrc/updating_lyric.txt`)

(defwidget lyrics-widget []
  (label :text lyrics))

(defwindow lyrics-window
  :monitor 0
  :geometry (geometry :x "0"
                      :y "0"
                      :width "1px"
                      :height "50px"
                      :anchor "top left")
  :stacking "bottom"
  (lyrics-widget))
```

Replace `/path/to/pylrc/updating_lyric.txt` with the absolute path to where `main.py` is run from. Style your `eww.css` as desired.
