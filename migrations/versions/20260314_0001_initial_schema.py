"""Initial schema for GalliSwad backend."""

import sqlalchemy as sa
from alembic import op
from geoalchemy2 import Geography
from sqlalchemy.dialects import postgresql

revision = "20260314_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    op.create_table(
        "admin_users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_superuser", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_admin_users_email", "admin_users", ["email"], unique=True)

    op.create_table(
        "vendors",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("vendor_name", sa.String(length=120), nullable=False),
        sa.Column("phone_number", sa.String(length=20), nullable=False),
        sa.Column("city", sa.String(length=80), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_vendors_phone_number", "vendors", ["phone_number"], unique=True)

    op.create_table(
        "device_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("device_hash", sa.String(length=64), nullable=False),
        sa.Column("trust_score", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_device_sessions_device_hash", "device_sessions", ["device_hash"], unique=True)

    op.create_table(
        "food_trails",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("city", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_food_trails_city", "food_trails", ["city"], unique=False)
    op.create_index("ix_food_trails_title", "food_trails", ["title"], unique=False)

    op.create_table(
        "stalls",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("vendor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stall_name", sa.String(length=150), nullable=False),
        sa.Column("city", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("famous_food_items", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("price_range", sa.String(length=20), nullable=False),
        sa.Column("opening_hours", sa.String(length=120), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("location", Geography(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False),
        sa.Column("food_category", sa.String(length=80), nullable=False),
        sa.Column("qr_code_url", sa.String(length=255), nullable=True),
        sa.Column("average_rating", sa.Float(), nullable=False, server_default="0"),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("hygiene_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["vendor_id"], ["vendors.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_stalls_vendor_id", "stalls", ["vendor_id"], unique=False)
    op.create_index("ix_stalls_stall_name", "stalls", ["stall_name"], unique=False)
    op.create_index("ix_stalls_city", "stalls", ["city"], unique=False)
    op.create_index("ix_stalls_food_category", "stalls", ["food_category"], unique=False)
    op.create_index("ix_stalls_price_range", "stalls", ["price_range"], unique=False)
    op.create_index("ix_stalls_city_category", "stalls", ["city", "food_category"], unique=False)

    op.create_table(
        "food_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("stall_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("source", sa.String(length=40), nullable=False, server_default="vendor"),
        sa.Column("mention_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["stall_id"], ["stalls.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_food_items_stall_id", "food_items", ["stall_id"], unique=False)
    op.create_index("ix_food_items_stall_name", "food_items", ["stall_id", "name"], unique=True)

    op.create_table(
        "stall_photos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("stall_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("file_path", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["stall_id"], ["stalls.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_stall_photos_stall_id", "stall_photos", ["stall_id"], unique=False)

    op.create_table(
        "reviews",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("stall_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("device_session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("text_review", sa.Text(), nullable=True),
        sa.Column("mentioned_food_item", sa.String(length=120), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("review_location", Geography(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False),
        sa.Column("review_date", sa.Date(), nullable=False),
        sa.Column("visit_verified", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("hygiene_vote", sa.Integer(), nullable=True),
        sa.Column("trust_score_snapshot", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["device_session_id"], ["device_sessions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["stall_id"], ["stalls.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_reviews_stall_id", "reviews", ["stall_id"], unique=False)
    op.create_index("ix_reviews_device_session_id", "reviews", ["device_session_id"], unique=False)
    op.create_index("ux_reviews_device_stall_day", "reviews", ["stall_id", "device_session_id", "review_date"], unique=True)

    op.create_table(
        "review_photos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("review_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("file_path", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["review_id"], ["reviews.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_review_photos_review_id", "review_photos", ["review_id"], unique=False)

    op.create_table(
        "review_food_mentions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("review_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("food_item_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("mentioned_name", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["food_item_id"], ["food_items.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["review_id"], ["reviews.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_review_food_mentions_review_id", "review_food_mentions", ["review_id"], unique=False)

    op.create_table(
        "crowd_stats",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("stall_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hour_bucket", sa.DateTime(timezone=True), nullable=False),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("crowd_level", sa.String(length=20), nullable=False, server_default="low"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["stall_id"], ["stalls.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_crowd_stats_stall_id", "crowd_stats", ["stall_id"], unique=False)
    op.create_index("ux_crowd_stats_stall_hour", "crowd_stats", ["stall_id", "hour_bucket"], unique=True)

    op.create_table(
        "trail_stalls",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("trail_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stall_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stop_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["stall_id"], ["stalls.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["trail_id"], ["food_trails.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_trail_stalls_trail_id", "trail_stalls", ["trail_id"], unique=False)
    op.create_index("ix_trail_stalls_stall_id", "trail_stalls", ["stall_id"], unique=False)
    op.create_index("ux_trail_stall_unique", "trail_stalls", ["trail_id", "stall_id"], unique=True)

    op.create_table(
        "stall_suggestions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("submitted_by_device_session_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("stall_name", sa.String(length=150), nullable=False),
        sa.Column("vendor_name", sa.String(length=120), nullable=True),
        sa.Column("city", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("famous_food_items", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("price_range", sa.String(length=20), nullable=True),
        sa.Column("opening_hours", sa.String(length=120), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("location", Geography(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False),
        sa.Column("food_category", sa.String(length=80), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="pending"),
        sa.Column("admin_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["submitted_by_device_session_id"], ["device_sessions.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_stall_suggestions_status", "stall_suggestions", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_stall_suggestions_status", table_name="stall_suggestions")
    op.drop_table("stall_suggestions")
    op.drop_index("ux_trail_stall_unique", table_name="trail_stalls")
    op.drop_index("ix_trail_stalls_stall_id", table_name="trail_stalls")
    op.drop_index("ix_trail_stalls_trail_id", table_name="trail_stalls")
    op.drop_table("trail_stalls")
    op.drop_index("ux_crowd_stats_stall_hour", table_name="crowd_stats")
    op.drop_index("ix_crowd_stats_stall_id", table_name="crowd_stats")
    op.drop_table("crowd_stats")
    op.drop_index("ix_review_food_mentions_review_id", table_name="review_food_mentions")
    op.drop_table("review_food_mentions")
    op.drop_index("ix_review_photos_review_id", table_name="review_photos")
    op.drop_table("review_photos")
    op.drop_index("ux_reviews_device_stall_day", table_name="reviews")
    op.drop_index("ix_reviews_device_session_id", table_name="reviews")
    op.drop_index("ix_reviews_stall_id", table_name="reviews")
    op.drop_table("reviews")
    op.drop_index("ix_stall_photos_stall_id", table_name="stall_photos")
    op.drop_table("stall_photos")
    op.drop_index("ix_food_items_stall_name", table_name="food_items")
    op.drop_index("ix_food_items_stall_id", table_name="food_items")
    op.drop_table("food_items")
    op.drop_index("ix_stalls_city_category", table_name="stalls")
    op.drop_index("ix_stalls_price_range", table_name="stalls")
    op.drop_index("ix_stalls_food_category", table_name="stalls")
    op.drop_index("ix_stalls_city", table_name="stalls")
    op.drop_index("ix_stalls_stall_name", table_name="stalls")
    op.drop_index("ix_stalls_vendor_id", table_name="stalls")
    op.drop_table("stalls")
    op.drop_index("ix_food_trails_title", table_name="food_trails")
    op.drop_index("ix_food_trails_city", table_name="food_trails")
    op.drop_table("food_trails")
    op.drop_index("ix_device_sessions_device_hash", table_name="device_sessions")
    op.drop_table("device_sessions")
    op.drop_index("ix_vendors_phone_number", table_name="vendors")
    op.drop_table("vendors")
    op.drop_index("ix_admin_users_email", table_name="admin_users")
    op.drop_table("admin_users")
