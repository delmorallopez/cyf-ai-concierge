from volunteer_registration import registration_status_reply


VOLUNTEER_URL = "https://codeyourfuture.io/volunteers/"
TRAINEE_URL = "https://codeyourfuture.io/become-a-student/"


def test_paused_registration_reply():
    reply = registration_status_reply({
        "status": "paused",
        "signup_url": None,
    })

    assert "temporarily paused" in reply.lower()
    assert VOLUNTEER_URL in reply
    assert TRAINEE_URL not in reply


def test_unknown_registration_reply():
    reply = registration_status_reply({
        "status": "unknown",
        "signup_url": None,
    })

    assert "cannot confirm" in reply.lower()
    assert VOLUNTEER_URL in reply
    assert TRAINEE_URL not in reply


def test_open_link_does_not_guarantee_registration():
    reply = registration_status_reply({
        "status": "open",
        "signup_url": (
            "https://codeyourfuture.io/volunteer-registration/"
        ),
    })

    assert "registration is open" not in reply.lower()
    assert "cannot confirm" in reply.lower()
    assert TRAINEE_URL not in reply
