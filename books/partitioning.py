"""
Partitioning configuration for automatically managing PartitionedBook partitions
Creates partitions for historical data (2022+) and future data automatically
"""
from datetime import datetime, timezone
from psqlextra.partitioning import (
    PostgresPartitioningManager,
    PostgresPartitioningConfig,
    PostgresTimePartitioningStrategy,
    PostgresTimePartitionSize,
)

from .models import PartitionedBook


# Create partitioning manager with historical data support
manager = PostgresPartitioningManager([
    PostgresPartitioningConfig(
        model=PartitionedBook,
        strategy=PostgresTimePartitioningStrategy(
            start_datetime=datetime(2022, 1, 1, tzinfo=timezone.utc),  # Start from 2022
            size=PostgresTimePartitionSize(years=1),  # Each partition = 1 year
            count=15,  # Create 15 partitions: 2022-2036 (scales automatically)
            max_age=None,  # Never delete old partitions
        ),
    ),
])
