# Scripted MCP-session illustration. Not the README demo.
# Live recording: assets/ptai-demo.gif from `bash assets/ptai-demo-runner.sh`.
#
# Renders assets/demo.sh (echoed session, no live ptai) into assets/demo.gif.
#
# Render:
#   # one-time install of vhs runtime deps:
#   #   sudo apt install -y ffmpeg ttyd        (Linux)
#   #   brew install ffmpeg ttyd               (macOS)
#   # one-time install of vhs itself:
#   #   curl -sL https://github.com/charmbracelet/vhs/releases/latest/download/vhs_<v>_Linux_x86_64.tar.gz | tar xz
#   #   sudo mv vhs /usr/local/bin/
#   # then:
#   CHROME_NO_SANDBOX=true vhs assets/demo.tape   # writes assets/demo.gif
#
# When you record a real engagement (asciinema → agg → gif), drop the
# resulting demo.gif in this directory and the README embed will pick
# up the new file automatically.

Output assets/demo.gif

Set FontSize 16
Set Width 1200
Set Height 700
Set Theme "Dracula"
Set TypingSpeed 0ms
Set PlaybackSpeed 1.0
Set Padding 20

# Run the entire demo in one shell invocation. No real commands are
# executed; the script `echo`s a styled session.
Hide
Type "bash assets/demo.sh"
Enter
Show

Sleep 16s
