# Thinkin'in

My very first game (created in 2007), also my first time using python (I haven't used it again).

It was developed using python2.4 and pygame.
I had to port it to python3, but only a few changes were needed.

## dependencies

python 3
[pygame-ce](https://pyga.me/) (maintained fork of pygame, ships prebuilt wheels for recent Python versions such as 3.14)

`play.sh` creates a local virtualenv in `.venv/` and installs `pygame-ce` automatically on first run. To do it manually:

```
python3 -m venv .venv
.venv/bin/pip install pygame-ce
```

## how to run

```sh
./play.sh
```

## pygame M1 issue

https://github.com/pygame/pygame/issues/2346#issuecomment-790740199

