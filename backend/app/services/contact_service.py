"""Contact form service."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.database.models import Contact
from app.schemas.contact import ContactRequest, ContactResponse


class ContactService:
    """Service layer for contact form submissions."""

    @staticmethod
    def create_contact(db: Session, request: ContactRequest) -> ContactResponse:
        """Persist contact form submission to database."""
        record = Contact(
            name=request.name.strip(),
            email=str(request.email).strip(),
            subject=request.subject.strip(),
            message=request.message.strip(),
            created_at=datetime.utcnow(),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return ContactResponse(
            message="Thank you! Your message has been received.",
            id=record.id,
        )
