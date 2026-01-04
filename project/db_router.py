from project.middleware import get_current_country


class CountryShardRouter:
    """
    Database router for country-based sharding.
    Routes database operations based on country:
    - Egypt -> django_async_db_shard_1
    - USA -> django_async_db_shard_2
    - Others/No country -> default

    Country can be provided via:
    1. Request query parameter: ?country=egypt
    2. Request header: X-Country: egypt
    3. Explicit hint: Model.objects.db_manager(hints={'country': 'egypt'})
    """

    def _get_country(self, hints):
        """Get country from hints or thread-local storage."""
        # First check explicit hints
        country = hints.get("country")
        if not country:
            # Fall back to thread-local storage (from middleware)
            country = get_current_country()
        return country

    def _route_db(self, country):
        """Determine which database to use based on country."""
        if country:
            country_lower = country.lower()
            if country_lower == "egypt":
                return "django_async_db_shard_1"
            elif country_lower == "usa":
                return "django_async_db_shard_2"
        return "default"

    def db_for_read(self, model, **hints):
        """
        Route read operations based on country hint.
        """
        country = self._get_country(hints)
        return self._route_db(country)

    def db_for_write(self, model, **hints):
        """
        Route write operations based on country hint.
        """
        country = self._get_country(hints)
        return self._route_db(country)

    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow relations if objects are in the same database.
        """
        db1 = obj1._state.db or "default"
        db2 = obj2._state.db or "default"
        return db1 == db2

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Allow migrations on all databases.
        """
        return True
