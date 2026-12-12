from unittest.mock import Mock

from app.services.email import send_email


def test_send_email(monkeypatch):
    send_mock = Mock(return_value={"id": "test-email-id"})
    monkeypatch.setattr("app.services.email.resend.Emails.send", send_mock)

    result = send_email(
        to="eliormangistu@gmail.com",
        subject="Job Matcher - Email Test",
        html="""
            <h2>Hello!</h2>
            <p>Your Job Matcher email service is working.</p>
        """,
    )

    assert result is True
    send_mock.assert_called_once()
