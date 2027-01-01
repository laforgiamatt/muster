set -eu
SRC=$PWD/desktop/launcher.go
cd "$1"
export GOCACHE=$PWD/gocache CGO_ENABLED=0
GOOS=windows GOARCH=amd64 go/bin/go build -trimpath -ldflags="-H windowsgui" -o Muster.exe "$SRC" &
GOOS=darwin GOARCH=arm64 go/bin/go build -trimpath -o Muster-aarch64 "$SRC" &
GOOS=darwin GOARCH=amd64 go/bin/go build -trimpath -o Muster-x86_64 "$SRC" &
wait
ls -lh Muster*
