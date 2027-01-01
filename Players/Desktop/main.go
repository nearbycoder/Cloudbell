// Cloudbell's offline player serves only the embedded game on loopback.
package main

import (
	"embed"
	"fmt"
	"io/fs"
	"log"
	"mime"
	"net"
	"net/http"
	"os/exec"
	"runtime"
	"time"
)

//go:embed all:play
var assets embed.FS

func main() {
	// Keep the origin stable across runs for browser saves.
	listener, err := net.Listen("tcp4", "127.0.0.1:8167")
	if err != nil {
		log.Fatal(err)
	}
	const url = "http://127.0.0.1:8167/"
	fmt.Println("Open", url, "to play Cloudbell. Close this window to stop the game server.")
	var launch *exec.Cmd
	switch runtime.GOOS {
	case "windows":
		launch = exec.Command("rundll32.exe", "url.dll,FileProtocolHandler", url)
	case "darwin":
		launch = exec.Command("open", url)
	default:
		launch = exec.Command("xdg-open", url)
	}
	go func() {
		if err := launch.Run(); err != nil {
			log.Print(err)
		}
	}()
	mime.AddExtensionType(".wasm", "application/wasm")
	mime.AddExtensionType(".js", "text/javascript")
	root, err := fs.Sub(assets, "play")
	if err != nil {
		log.Fatal(err)
	}
	server := http.Server{Handler: http.FileServer(http.FS(root)), ReadHeaderTimeout: 5 * time.Second}
	log.Fatal(server.Serve(listener))
}
