from sqlalchemy import select
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import aliased

from app.models.project_models import Project
from app.models.user_models import User


def print_sql(stmt):
    print(
        stmt.compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )



Creator = aliased(User)
Owner = aliased(User)
        
list_stmt = (
            select(
                Project.id,
                Project.name,
                Project.code,
                Project.description,
                Project.status,
                Project.owner_id,
                Project.creator_id,
                Creator.username.label("creator_name"),
                Owner.username.label("owner_name")
                )
                .outerjoin(
                Creator,
                Project.creator_id == Creator.id,
                )
                .outerjoin(
                    Owner,
                Project.owner_id == Owner.id
                    )
                .offset(offset=0).limit(10).order_by(Project.updated_at.desc()))

print_sql(stmt=list_stmt)