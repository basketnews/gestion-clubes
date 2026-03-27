from django.db.utils import OperationalError, ProgrammingError

from .models import ConfiguracionClub


def club_config(request):
    try:
        config = ConfiguracionClub.get_config()
    except (OperationalError, ProgrammingError):
        config = None

    return {"club_config": config}
