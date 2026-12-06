# KodeKloud Downloader

## Disclaimer
Please read the following disclaimer carefully before using the Downloader CLI Tool.

- The CLI Tool is intended for personal use only. By using this tool, you agree to use it at your own risk and assume full responsibility for any consequences that may arise from its use. The developers and contributors of this tool are not responsible for any damages or losses that may occur from its use.

- The use of this tool to download premium courses is for educational purposes only. You must have the proper authorization or permission from the course provider to access the content legally.

- It is strictly prohibited to distribute or share the downloaded content through any means, including but not limited to uploading to file-sharing platforms, torrent sites, or any other form of digital or physical distribution. Doing so is a violation of copyright laws and may result in legal consequences.

---

## Features

- [x] Download video lessons in selected quality
- [x] Organizes downloaded content in a structured folder hierarchy
- [x] Download resources (PDFs, etc.) alongside video lessons

---

## Prerequisites

- **User need to enroll in the course before using the cli tool to download it**
- Python 3.8 or higher
- ffmpeg

<details>
    <summary>How to Install FFmpeg on Linux, Mac, and Windows</summary>

# How to Install FFmpeg on Linux, Mac, and Windows

FFmpeg is a powerful and flexible multimedia processing tool that can handle a wide range of tasks, such as video and audio conversion, streaming, and recording. In this guide, we will show you how to install FFmpeg on Linux, Mac, and Windows operating systems.

## Linux

### Ubuntu and Debian-based distributions

1.  Update the package lists for upgrades and new package installations.

`sudo apt update`

1.  Install FFmpeg using the following command:

`sudo apt install ffmpeg`

### Fedora

1.  Install FFmpeg using the following command:

`sudo dnf install ffmpeg`

### Arch Linux and Manjaro

1.  Install FFmpeg using the following command:

`sudo pacman -S ffmpeg`

## Mac

### Using Homebrew

If you don't have Homebrew installed, you can install it by following the instructions on the [official Homebrew website](https://brew.sh/).

Update Homebrew to ensure you have the latest package information:

`brew update`

1.  Install FFmpeg using the following command:

`brew install ffmpeg`

### Using MacPorts

If you don't have MacPorts installed, you can install it by following the instructions on the [official MacPorts website](https://www.macports.org/install.php).

Update MacPorts to ensure you have the latest package information:

`sudo port selfupdate`

1.  Install FFmpeg using the following command:

`sudo port install ffmpeg`

## Windows

### Using Chocolatey

If you don't have Chocolatey installed, you can install it by following the instructions on the [official Chocolatey website](https://chocolatey.org/install).

Open an elevated Command Prompt (run as Administrator) and install FFmpeg using the following command:

`choco install ffmpeg`

### Using Scoop

If you don't have Scoop installed, you can install it by following the instructions on the [official Scoop website](https://scoop.sh/).

Open a PowerShell terminal and install FFmpeg using the following command:

`scoop install ffmpeg`

After following these steps, FFmpeg should be installed on your system. You can check the installation by running the following command in your terminal or command prompt:

`ffmpeg -version`

This will display the FFmpeg version and build information, confirming that the installation was successful.

</details>



## 🔐 Authentication

You have two options to authenticate:

### Option 1: Browser-based (recommended)

```console
kodekloud dl --browser -o .
```

Lists available courses and connects to Chrome to reuse authorization from the
signed-in KodeKloud app. Requires `pip install "kodekloud-downloader[browser]"`.

### Option 2: Cookie file (legacy)

Cookie-file authentication is retained for older sessions, but browser-based
authentication is recommended for the current KodeKloud app. See the
[authentication details](#authentication-1) below.

![](/static/cookie-demo.png)

## 💻 Installation

```console
pip install -U kodekloud-downloader
```

For **browser-based authentication** (avoids manual cookie setup):

```console
pip install -U "kodekloud-downloader[browser]"
```

You can also install the latest main changes:

```console
pip install -U git+https://github.com/debakarr/kodekloud-downloader.git
```

## 🛠️ Development Setup

### Prerequisites
- Python 3.8 or higher
- [uv](https://docs.astral.sh/uv/) (fast Python package manager)

### Setup

Clone the repository and install dependencies:

```console
git clone https://github.com/debakarr/kodekloud-downloader.git
cd kodekloud-downloader
uv sync --group dev
```

### Code Quality

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting:

```console
# Lint
uv run ruff check src/ tests/

# Format
uv run ruff format src/ tests/
```

### Type Checking

```console
uv run mypy src/
```

### Running Tests

```console
uv run pytest --cov=src/
```

### Authentication

#### Option A: Browser-based (recommended, automatic)

If you installed with `[browser]` extras, use the `--browser` flag to get the
API authorization from your signed-in Chrome browser:

```console
# 1. Start Chrome with remote debugging enabled (if it is not already running):
google-chrome --remote-debugging-port=9222

# 2. Sign in at https://app.kodekloud.com

# 3. Run the downloader:
kodekloud dl --browser -o . "https://app.kodekloud.com/learn/course/..."
```

The tool connects to Chrome via the DevTools Protocol and reads the authorization
header used by the signed-in KodeKloud app. Chrome stays open, and rerunning the
command picks up the app's current authorization.

> **Environment variable**: You can set `KODEKLOUD_USE_BROWSER=1` to make
> `--browser` the default behavior without passing the flag each time.

#### Option B: Cookie file (legacy)

Export cookies from kodekloud.com after signing in. Use a browser extension like
[Get cookies.txt LOCALLY](https://chrome.google.com/webstore/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc)
and save to `kodekloud.com_cookies.txt`.

Cookie-file authentication is retained for older sessions. The current KodeKloud
app may require an API authorization that is not available in a cookie export; if
this option returns 401, use browser-based authentication instead.

For legacy sessions, standard export extensions may not capture the HttpOnly
`session-cookie`, so you can add it manually:

1. Open DevTools (`F12`) on [learn.kodekloud.com](https://learn.kodekloud.com)
2. Go to **Application** → **Storage** → **Cookies** → `https://learn.kodekloud.com`
3. Find `session-cookie`, copy its **Value** (a long JWT token)
4. Append this line to your cookie file (replace `<VALUE>`):
   ```
   .kodekloud.com	TRUE	/	TRUE	0	session-cookie	<VALUE>
   ```

The `session-cookie` expires after ~1 hour. When you get a 401 error, repeat steps 1-4.

> **Tip**: Install with `[browser]` extras and use `--browser` to skip all manual steps.

## Try in Browser
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1GsgFcqa_43GYeDKmoa0CXsRfDySrzvzT?usp=sharing)

## 📚 Usage

After installing the package, you can use the `kodekloud dl` command to download courses:

```console
kodekloud dl --help
Usage: kodekloud dl [OPTIONS] [COURSE_URL]

Options:
  -q, --quality [360p|480p|540p|720p|1080p]
                                  Quality of the video to be downloaded.
  -o, --output-dir TEXT           Output directory where downloaded files will
                                  be store.
  -c, --cookie TEXT               Cookie file exported from browser. Not needed
                                  with --browser.
  --browser                       Use authorization from signed-in Chrome
                                  (requires playwright).
  -mdc, --max-duplicate-count INTEGER
                                  If same video is downloaded this many times,
                                  then download stops
  --help                          Show this message and exit.
```

Here is an example:

### 🔍 Browse and download courses

Run `kodekloud dl` without a course URL to browse your available courses. You
can also pass the KodeKloud dashboard URL to open the same course-selection
flow:

```console
kodekloud dl --browser -o .
# or
kodekloud dl --browser -o . "https://app.kodekloud.com/learn/dashboard/courses"
```

The course list is sorted alphabetically by name. At the search prompt, press
Enter to show all courses, or filter by words from a course name, category, or
plan. Use `category:` or `plan:` for explicit filters, and combine terms to
narrow results (all terms must match):

```text
kubernetes
category:aws
plan:pro
category:kubernetes plan:standard
```

The table shows how many courses matched. Enter the displayed course numbers or
ranges to select them, for example `1, 6-9, 10-11`. Numbers refer to the
filtered list shown on screen. To download one course directly, pass its course
URL instead of the dashboard URL.

You can also use `kodekloud dl-quiz` to download all quiz in a markdown file.

```css
kodekloud dl-quiz --help
Usage: kodekloud dl-quiz [OPTIONS]

Options:
  -o, --output-dir TEXT  Output directory where quiz markdown file will be
                         saved.
  --sep                  Write in seperate markdown files.
  --help                 Show this message and exit.
```

Here is an example:

`kodekloud dl-quiz -o KodeKloudQuiz`

or download seperate markdown file.

`kodekloud dl-quiz -o KodeKloudQuiz --sep`

To convert the quiz markdown to PDF you can use any online PDF converter like [aconvert](https://www.aconvert.com/pdf/md-to-pdf/), or [md2pdf](https://md2pdf.netlify.app/). You can also use [`grip`](https://github.com/joeyespo/grip). Or you can also create a [GitHub Gist](https://gist.github.com/) and then use your browser to convert the page into PDF.

![](./static/KodeKloud_Quiz.png)

## Colab Notebook to download directly in Personal GDrive

You can open [this notebook](https://colab.research.google.com/drive/1GsgFcqa_43GYeDKmoa0CXsRfDySrzvzT?usp=sharing) with your google account were you want to download the course. Please note that you should open with the same account for which you want to link the drive.

## Troubleshoot

If you are getting the below message while downloading course, make sure you have the proper plan.

```console
requests.exceptions.HTTPError: 403 Client Error: Forbidden for url
```

---

If a lesson request returns 401, browser mode refreshes authorization and retries
that request once. If it still fails, sign in again in the open Chrome window and
rerun the command. Also verify that the account is enrolled in the course.
Cookie-file authentication cannot refresh authorization during a download, so
use `--browser` if a long course run expires.

```console
requests.exceptions.HTTPError: 401 Client Error: Unauthorized for url
```
