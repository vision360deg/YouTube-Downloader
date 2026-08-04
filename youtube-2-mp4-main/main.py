import os
import re
from yt_dlp import YoutubeDL
from rich.console import Console

ascii_art = """
██╗   ██╗ ██████╗ ██╗   ██╗████████╗██╗   ██╗██████╗ ███████╗    ██████╗     ███╗   ███╗██████╗ ██╗  ██╗
╚██╗ ██╔╝██╔═══██╗██║   ██║╚══██╔══╝██║   ██║██╔══██╗██╔════╝    ╚════██╗    ████╗ ████║██╔══██╗██║  ██║
 ╚████╔╝ ██║   ██║██║   ██║   ██║   ██║   ██║██████╔╝█████╗       █████╔╝    ██╔████╔██║██████╔╝███████║
  ╚██╔╝  ██║   ██║██║   ██║   ██║   ██║   ██║██╔══██╗██╔══╝      ██╔═══╝     ██║╚██╔╝██║██╔═══╝ ╚════██║
   ██║   ╚██████╔╝╚██████╔╝   ██║   ╚██████╔╝██████╔╝███████╗    ███████╗    ██║ ╚═╝ ██║██║          ██║
   ╚═╝    ╚═════╝  ╚═════╝    ╚═╝    ╚═════╝ ╚═════╝ ╚══════╝    ╚═╝     ╚═╝╚═╝          ╚═╝

"""

class YouTubeDownloader:

    def __init__(self) -> None:
        self.console = Console()
        self.download_folder_name = "Downloads"
        self.resolutions = ["240p", "360p", "480p", "720p", "1080p", "1440p", "2160p"]
        self.done_message = "---------------------------------- DONE :)"


    @property
    def downloads_folder(self):
        if not os.path.exists(self.download_folder_name):
            os.mkdir(self.download_folder_name)
        return self.download_folder_name


    def main_menu(self):
        while True:
            os.system("clear" if not os.name == "nt" else "cls")
            self.console.print(ascii_art, justify="center", style="#D3869B bold")
            self.console.print(
                "[cyan]:: Download YouTube Videos ::[cyan]\n", justify="center", end=""
            )
            self.console.print(
                "1. Download Single Video      2. Download Playlist     3. Exit",
                justify="center",
            )
            choice = self.styled_input("Enter your choice: ", style="bold green")

            if choice == "3":
                break
            if choice not in ("1", "2"):
                self.console.print(
                    "[bold red]Invalid choice. Please try again.[/bold red]"
                )
                continue

            _for = "Video" if choice == "1" else "Playlist"
            video_url = self.get_video_url(_for)
            resolution = self.styled_input(f"Please select a resolution {self.resolutions}: ")

            if choice == "1":
                self.download_single_video(video_url, resolution)
            else:
                self.download_playlist(video_url, resolution)

            self.styled_input("Press Enter to continue...")

    def styled_input(self, prompt: str, style=None):
        if style:
            self.console.print(prompt, style=style, end="")
        else:
            self.console.print(prompt, end="")
        return input()


    def get_video_url(self, _for):
        while True:
            url = self.styled_input(f"Enter YouTube {_for} URL: ", style="bold blue")

            if url.startswith(("https://www.youtube.com", "www.youtube.com", "youtube.com", "https://youtu.be")):
                return url

            self.console.print("[bold red]Invalid URL. Please try again.[/bold red]")


    def build_format(self, resolution):
        # Exact height if available, else best available at or below it, else overall best
        match = re.match(r"(\d+)p?$", resolution.strip())
        if not match:
            return "bv*+ba/b"
        height = match.group(1)
        return f"bv*[height={height}]+ba/bv*[height<={height}]+ba/b"


    def ydl_opts(self, resolution, outtmpl):
        return {
            "format": self.build_format(resolution),
            "outtmpl": outtmpl,
            "merge_output_format": "mp4",
            "retries": 5,
            "progress_hooks": [self.on_progress],
            "noplaylist": False,
            "quiet": True,
            "no_warnings": True,
        }


    def download_single_video(self, video_url, resolution):
        outtmpl = os.path.join(self.downloads_folder, "%(title)s.%(ext)s")
        with YoutubeDL(self.ydl_opts(resolution, outtmpl)) as ydl:
            ydl.download([video_url])

        print(self.done_message)


    def download_playlist(self, playlist_url, resolution):
        outtmpl = "%(playlist_title)s/%(playlist_index)s. %(title)s.%(ext)s"
        with YoutubeDL(self.ydl_opts(resolution, outtmpl)) as ydl:
            ydl.download([playlist_url])

        print(self.done_message)


    def on_progress(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                percentage = d["downloaded_bytes"] / total * 100
                print(f"Downloading... {percentage:.2f}% complete", end="\r")
        elif d["status"] == "finished":
            print()


if __name__ == "__main__":
    downloader = YouTubeDownloader()
    downloader.main_menu()
