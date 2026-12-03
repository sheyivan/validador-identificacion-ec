def pytest_configure():
    try:
        from django.conf import settings
    except ImportError:
        return
    if not settings.configured:
        settings.configure(USE_I18N=False)
        import django

        django.setup()
