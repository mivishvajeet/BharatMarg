"""add_highway_and_toll_layers
Revision ID: 8f1c2d4a6b90
Revises: 16568c3702de
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
import app.database

revision: str = "8f1c2d4a6b90"
down_revision: Union[str, None] = "16568c3702de"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table("highway_segments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(160), nullable=False),
        sa.Column("highway_type", sa.String(24), nullable=False),
        sa.Column("highway_code", sa.String(32)), sa.Column("old_highway_code", sa.String(32)),
        sa.Column("name", sa.String(255)), sa.Column("state_id", sa.Integer(), sa.ForeignKey("states.id")),
        sa.Column("state_name", sa.String(128)), sa.Column("length_km", sa.Float()),
        sa.Column("status", sa.String(32), nullable=False, server_default="unknown"),
        sa.Column("agency", sa.String(128)), sa.Column("geometry", app.database.GeometryColumn("MULTILINESTRING", 4326)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("data_sources.id"), nullable=False),
        sa.Column("source_record_id", sa.Integer(), sa.ForeignKey("source_records.id")),
        sa.Column("as_of_date", sa.Date()), sa.Column("last_verified_at", sa.Date()),
        sa.Column("created_at", sa.DateTime(timezone=True)), sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("source_id", "external_id", name="uq_highway_segment_source_external"))
    op.create_index("ix_highway_segments_code_state", "highway_segments", ["highway_code", "state_id"])
    op.create_index("ix_highway_segments_type_status", "highway_segments", ["highway_type", "status"])
    op.create_index("ix_highway_segments_highway_code", "highway_segments", ["highway_code"])
    op.create_index("ix_highway_segments_state_id", "highway_segments", ["state_id"])
    op.create_index("ix_highway_segments_state_name", "highway_segments", ["state_name"])
    op.create_index("ix_highway_segments_source_id", "highway_segments", ["source_id"])
    op.create_table("highway_status_records",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("highway_code", sa.String(32)),
        sa.Column("state_name", sa.String(128), nullable=False), sa.Column("project_name", sa.String(255)),
        sa.Column("status", sa.String(32), nullable=False), sa.Column("length_km", sa.Float()),
        sa.Column("agency", sa.String(128)), sa.Column("source_id", sa.Integer(), sa.ForeignKey("data_sources.id"), nullable=False),
        sa.Column("source_record_id", sa.Integer(), sa.ForeignKey("source_records.id")),
        sa.Column("as_of_date", sa.Date()), sa.Column("notes", sa.Text()))
    op.create_index("ix_highway_status_code_state", "highway_status_records", ["highway_code", "state_name"])
    op.create_index("ix_highway_status_state_status", "highway_status_records", ["state_name", "status"])
    op.create_index("ix_highway_status_records_highway_code", "highway_status_records", ["highway_code"])
    op.create_table("toll_plazas",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("external_id", sa.String(160), nullable=False),
        sa.Column("plaza_name", sa.String(255), nullable=False), sa.Column("highway_code", sa.String(32)),
        sa.Column("state_name", sa.String(128)), sa.Column("stretch_name", sa.String(255)),
        sa.Column("lat", sa.Float()), sa.Column("lon", sa.Float()), sa.Column("geom", app.database.GeometryColumn("POINT", 4326)),
        sa.Column("is_etc_live", sa.Boolean()), sa.Column("fee_rates_json", sa.Text()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("data_sources.id"), nullable=False),
        sa.Column("source_record_id", sa.Integer(), sa.ForeignKey("source_records.id")),
        sa.Column("as_of_date", sa.Date()), sa.Column("last_verified_at", sa.Date()),
        sa.Column("match_method", sa.String(32)), sa.Column("match_confidence", sa.Float()),
        sa.UniqueConstraint("source_id", "external_id", name="uq_toll_plaza_source_external"))
    op.create_index("ix_toll_plazas_highway_state", "toll_plazas", ["highway_code", "state_name"])
    op.create_index("ix_toll_plazas_coords", "toll_plazas", ["lat", "lon"])
    op.create_index("ix_toll_plazas_plaza_name", "toll_plazas", ["plaza_name"])
    op.create_index("ix_toll_plazas_highway_code", "toll_plazas", ["highway_code"])
    op.create_index("ix_toll_plazas_state_name", "toll_plazas", ["state_name"])
    op.create_index("ix_toll_plazas_source_id", "toll_plazas", ["source_id"])
    if op.get_bind().dialect.name == "postgresql":
        op.execute("CREATE INDEX IF NOT EXISTS ix_highway_segments_geometry_gist ON highway_segments USING GIST (geometry)")
        op.execute("CREATE INDEX IF NOT EXISTS ix_toll_plazas_geom_gist ON toll_plazas USING GIST (geom)")

def downgrade() -> None:
    op.drop_table("toll_plazas")
    op.drop_table("highway_status_records")
    op.drop_table("highway_segments")