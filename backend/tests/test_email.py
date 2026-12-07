from app.services.email import send_email


def test_send_email():
    result = send_email(
        to="eliormangistu@gmail.com",
        subject="Job Matcher - Email Test",
        html="""
            <h2>Hello!</h2>
            <p>Your Job Matcher email service is working.</p>
        """,
    )

    assert result is True
