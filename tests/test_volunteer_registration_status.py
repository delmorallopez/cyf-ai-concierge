from volunteer_registration import detect_registration_status


def test_explicit_registration_pause():
    html = """
    <html>
      <body>
        <h2>Volunteer registration is temporarily paused.</h2>
        <p>We're pausing onboarding to reconnect with current members.
        Please check back soon.</p>
      </body>
    </html>
    """

    result = detect_registration_status(html)

    assert result["status"] == "paused"
    assert result["signup_url"] is None


def test_pause_takes_priority_over_signup_link():
    html = """
    <html>
      <body>
        <p>Volunteer registration is temporarily paused.</p>
        <a href="/volunteer-signup/">Sign up to volunteer</a>
      </body>
    </html>
    """

    result = detect_registration_status(html)

    assert result["status"] == "paused"
    assert result["signup_url"] is None


def test_generic_volunteer_page_is_not_open_registration():
    html = """
    <html>
      <body>
        <h1>Volunteer with CodeYourFuture</h1>
        <a href="/volunteers/">Learn about volunteering</a>
      </body>
    </html>
    """

    result = detect_registration_status(html)

    assert result["status"] == "unknown"
    assert result["signup_url"] is None


def test_trainee_signup_link_is_not_volunteer_registration():
    html = """
    <html>
      <body>
        <a href="https://codeyourfuture.io/become-a-student/">
          Sign up to volunteer
        </a>
      </body>
    </html>
    """

    result = detect_registration_status(html)

    assert result["status"] == "unknown"
    assert result["signup_url"] is None


def test_unverified_external_signup_link_is_not_accepted():
    html = """
    <html>
      <body>
        <a href="https://example.com/register">
          Sign up to volunteer
        </a>
      </body>
    </html>
    """

    result = detect_registration_status(html)

    assert result["status"] == "unknown"
    assert result["signup_url"] is None


def test_live_checker_detects_paused_registration(monkeypatch):
    import volunteer_registration

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self):
            return (
                b"<html><body>"
                b"Volunteer registration is temporarily paused."
                b"</body></html>"
            )

    def fake_urlopen(request, timeout):
        assert timeout == 5
        assert request.full_url == (
            "https://codeyourfuture.io/volunteers/"
        )
        return FakeResponse()

    monkeypatch.setattr(
        volunteer_registration,
        "urlopen",
        fake_urlopen,
        raising=False,
    )

    result = volunteer_registration.check_registration_status()

    assert result["status"] == "paused"
    assert result["signup_url"] is None


def test_live_checker_handles_network_failure(monkeypatch):
    import volunteer_registration

    def fake_urlopen(request, timeout):
        raise TimeoutError("Website timed out")

    monkeypatch.setattr(
        volunteer_registration,
        "urlopen",
        fake_urlopen,
        raising=False,
    )

    result = volunteer_registration.check_registration_status()

    assert result["status"] == "unknown"
    assert result["signup_url"] is None
