"""Migration slice 0001 — tenancy + identity + organization.

Creates the tables listed in BRD/FSD §11.1 (tenancy), §11.2
(identity) and the organization hierarchy (locations, bins), then
seeds the system domains, permission catalog, and system roles.

This migration is dependency-ordered: it only creates tables that
other slices reference (tenants, users, roles, locations).
"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "0001_tenancy_identity_organization"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    is_pg = bind.dialect.name == "postgresql"

    # --- Tenancy (BRD §11.1) ---
    op.create_table(
        "tenants",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("legal_name", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("default_currency", sa.String(length=3), nullable=False),
        sa.Column("timezone", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="trial"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "domains",
        sa.Column("id", sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column("code", sa.String(), nullable=False, unique=True),
        sa.Column("name", sa.String(), nullable=False),
    )

    op.create_table(
        "tenant_domains",
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("tenants.id"), primary_key=True),
        sa.Column("domain_id", sa.Integer(), sa.ForeignKey("domains.id"), primary_key=True),
        sa.Column("enabled_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "domain_id", name="uq_tenant_domains"),
    )

    # --- Identity (BRD §11.2) ---
    email_type = sa.Text()
    if is_pg:
        from sqlalchemy.dialects.postgresql import CITEXT

        email_type = CITEXT()

    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("email", email_type, nullable=False, unique=True),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("password_hash", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "tenant_memberships",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(), nullable=False, index=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "user_id", name="uq_tenant_memberships_tenant_user"),
    )

    op.create_table(
        "roles",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(), nullable=True, index=True),  # null = system role
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.UniqueConstraint("tenant_id", "code", name="uq_roles_tenant_code"),
    )

    op.create_table(
        "permissions",
        sa.Column("code", sa.String(), primary_key=True),
        sa.Column("description", sa.Text(), nullable=False),
    )

    op.create_table(
        "role_permissions",
        sa.Column("role_id", sa.Uuid(), sa.ForeignKey("roles.id"), primary_key=True),
        sa.Column("permission_code", sa.String(), sa.ForeignKey("permissions.code"), primary_key=True),
        sa.UniqueConstraint("role_id", "permission_code", name="uq_role_permissions"),
    )

    op.create_table(
        "role_assignments",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("membership_id", sa.Uuid(), sa.ForeignKey("tenant_memberships.id"), nullable=False),
        sa.Column("role_id", sa.Uuid(), sa.ForeignKey("roles.id"), nullable=False),
        sa.Column("scope_type", sa.String(), nullable=False),
        sa.Column("scope_location_id", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint(
            "(scope_type = 'GLOBAL' AND scope_location_id IS NULL) OR "
            "(scope_type = 'LOCATION' AND scope_location_id IS NOT NULL)",
            name="ck_role_assignments_scope",
        ),
    )
    if is_pg:
        op.create_index(
            "uq_role_assignment_global",
            "role_assignments",
            ["membership_id", "role_id"],
            unique=True,
            postgresql_where=sa.text("scope_type = 'GLOBAL'"),
        )
        op.create_index(
            "uq_role_assignment_location",
            "role_assignments",
            ["membership_id", "role_id", "scope_location_id"],
            unique=True,
            postgresql_where=sa.text("scope_type = 'LOCATION'"),
        )

    # --- Organization hierarchy ---
    op.create_table(
        "locations",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("domain_id", sa.Integer(), sa.ForeignKey("domains.id"), nullable=True),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("type", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="active"),
        sa.Column("timezone", sa.String(), nullable=True),
        sa.Column("address_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint(
            "type IN ('store','warehouse','plant','hub','virtual')",
            name="ck_locations_type",
        ),
        sa.UniqueConstraint("tenant_id", "code", name="uq_locations_tenant_code"),
    )
    op.create_index("ix_locations_tenant", "locations", ["tenant_id"])

    op.create_table(
        "bins",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("location_id", sa.Uuid(), sa.ForeignKey("locations.id"), nullable=False),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=True),
        sa.UniqueConstraint("location_id", "code", name="uq_bins_location_code"),
    )

    _seed_base_data()


def _seed_base_data() -> None:
    """Seed the system domains, permission catalog, and system roles."""
    import uuid

    import sqlalchemy as sa

    from ...shared.seed import PERMISSIONS, SYSTEM_DOMAINS, system_roles

    bind = op.get_bind()

    # Domains
    bind.execute(
        sa.table(
            "domains",
            sa.column("id", sa.Integer()),
            sa.column("code", sa.String()),
            sa.column("name", sa.String()),
        ).insert(),
        [
            {"id": d["id"], "code": d["code"], "name": d["name"]}
            for d in SYSTEM_DOMAINS
        ],
    )

    # Permission catalog (BRD §5.2 capability matrix).
    perm_table = sa.table(
        "permissions",
        sa.column("code", sa.String()),
        sa.column("description", sa.Text()),
    )
    bind.execute(
        perm_table.insert(),
        [{"code": c, "description": d} for c, d in PERMISSIONS],
    )

    # System roles (tenant_id = NULL).
    roles_table = sa.table(
        "roles",
        sa.column("id", sa.Uuid()),
        sa.column("tenant_id", sa.Uuid()),
        sa.column("code", sa.String()),
        sa.column("name", sa.String()),
    )
    rp_table = sa.table(
        "role_permissions",
        sa.column("role_id", sa.Uuid()),
        sa.column("permission_code", sa.String()),
    )

    for role in system_roles():
        bind.execute(
            roles_table.insert(),
            {
                "id": role["id"],
                "tenant_id": None,
                "code": role["code"],
                "name": role["name"],
            },
        )
        bind.execute(
            rp_table.insert(),
            [{"role_id": role["id"], "permission_code": p} for p in role["permissions"]],
        )


def downgrade() -> None:
    op.drop_table("bins")
    op.drop_table("locations")
    op.drop_table("role_assignments")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
    op.drop_table("roles")
    op.drop_table("tenant_memberships")
    op.drop_table("users")
    op.drop_table("tenant_domains")
    op.drop_table("domains")
    op.drop_table("tenants")