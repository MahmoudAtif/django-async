import threading

# Thread-local storage for country
_thread_locals = threading.local()


def get_current_country():
    """Get the current country from thread-local storage."""
    return getattr(_thread_locals, 'country', None)


def set_current_country(country):
    """Set the current country in thread-local storage."""
    _thread_locals.country = country


class CountryMiddleware:
    """
    Middleware to extract country from request and store it in thread-local storage.
    The country can be provided via:
    - Query parameter: ?country=egypt
    - Header: X-Country: egypt
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Extract country from query params or headers
        country = request.GET.get('country') or request.headers.get('X-Country')

        # Store in thread-local storage
        set_current_country(country)

        response = self.get_response(request)

        # Clean up thread-local storage
        set_current_country(None)

        return response
