"""Detect CYF volunteer registration status from official-page HTML."""

import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen


VOLUNTEER_PAGE = "https://codeyourfuture.io/volunteers/"


class VolunteerPageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.links = []
        self.current_href = None
        self.current_link_text = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current_href = dict(attrs).get("href")
            self.current_link_text = []

    def handle_data(self, data):
        self.text_parts.append(data)
        if self.current_href is not None:
            self.current_link_text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.current_href is not None:
            self.links.append((
                self.current_href,
                " ".join(self.current_link_text).strip(),
            ))
            self.current_href = None
            self.current_link_text = []


def detect_registration_status(html):
    """Return paused, open or unknown, with a verified signup URL."""

    parser = VolunteerPageParser()
    parser.feed(html)

    text = re.sub(
        r"\s+",
        " ",
        " ".join(parser.text_parts),
    ).lower()

    pause_patterns = (
        r"volunteer registration is (?:temporarily )?paused",
        r"volunteer (?:registration|onboarding) is (?:currently )?closed",
        r"pausing (?:volunteer )?onboarding",
    )

    if any(re.search(pattern, text) for pattern in pause_patterns):
        return {"status": "paused", "signup_url": None}

    for href, label in parser.links:
        if not re.search(
            r"\b(sign up|sign-up|signup|register|apply)\b",
            label.lower(),
        ):
            continue

        if not re.search(r"\bvolunteer(?:ing)?\b", label.lower()):
            continue

        url = urljoin(VOLUNTEER_PAGE, href)
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            continue

        hostname = (parsed.hostname or "").lower()

        if not (
            hostname == "codeyourfuture.io"
            or hostname.endswith(".codeyourfuture.io")
        ):
            continue

        registration_path = parsed.path.lower()

        if "become-a-student" in registration_path:
            continue

        if not re.search(
            r"volunteer",
            registration_path,
        ):
            continue

        if not re.search(
            r"sign-?up|register|registration|apply",
            registration_path,
        ):
            continue

        return {"status": "open", "signup_url": url}

    return {"status": "unknown", "signup_url": None}



def check_registration_status():
    """Check the current volunteer registration status on CYF's website."""

    request = Request(
        VOLUNTEER_PAGE,
        headers={
            "User-Agent": "CYF-AI-Concierge/1.0",
            "Accept": "text/html",
        },
    )

    try:
        with urlopen(request, timeout=5) as response:
            html = response.read().decode("utf-8", errors="replace")

        return detect_registration_status(html)

    except (OSError, ValueError, UnicodeError):
        return {"status": "unknown", "signup_url": None}


def registration_status_reply(result):
    """Create a cautious volunteer registration status response."""

    status = result.get("status", "unknown")

    if status == "paused":
        return (
            "Volunteer registration at CodeYourFuture is "
            "temporarily paused while CYF reconnects with "
            "existing volunteers. Please check the official "
            f"volunteer page for updates: {VOLUNTEER_PAGE}"
        )

    if status == "open":
        return (
            "I found a potential volunteer registration link, "
            "but I cannot confirm whether CYF is currently "
            "accepting new volunteer applications. Please check "
            f"the official volunteer page: {VOLUNTEER_PAGE}"
        )

    return (
        "I cannot confirm the current volunteer registration "
        "status because the official website could not be "
        "verified. Please check the official volunteer page "
        f"for updates: {VOLUNTEER_PAGE}"
    )


def is_volunteer_registration_question(question):
    """Identify questions about starting or registering as a volunteer."""

    q = re.sub(r"\s+", " ", question.lower()).strip()

    registration_terms = re.search(
        r"\b(sign[\s-]?up|register|registration|"
        r"apply|application|join)\b",
        q,
    )

    starting_terms = re.search(
        r"\b(where do i start|how do i start|"
        r"how to get started|how do i become)\b",
        q,
    )

    volunteer_context = re.search(
        r"\b(volunteer|volunteering|cyf)\b",
        q,
    )

    if registration_terms and volunteer_context:
        # Questions about applying as a trainee belong to trainee mode.
        if re.search(
            r"\b(trainee|student|programme|course)\b",
            q,
        ):
            return False

        return True

    if starting_terms and volunteer_context:
        return True

    return False
