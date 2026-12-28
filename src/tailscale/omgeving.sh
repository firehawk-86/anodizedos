# source this: everything of Go stays inside the project folder
export W=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); export GOPATH=$W/gopath GOCACHE=$W/cache GOMODCACHE=$W/gopath/mod GOTOOLCHAIN=local GOTELEMETRY=off GOENV=off GOFLAGS=-modcacherw
