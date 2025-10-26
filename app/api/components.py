from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.product import Product
from app.models.component import Component
from app.schemas.component import ComponentCreate, ComponentUpdate, ComponentResponse
from app.core.security import get_current_user

router = APIRouter(prefix="/api/components", tags=["components"])


@router.post("/", response_model=ComponentResponse, status_code=status.HTTP_201_CREATED)
async def create_component(
    component_data: ComponentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new component under a product. Only engineers and admins can create components."""

    if not current_user.is_engineer():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only engineers and admins can create components"
        )

    # Check if product exists
    result = await db.execute(select(Product).where(Product.id == component_data.product_id))
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    new_component = Component(
        name=component_data.name,
        description=component_data.description,
        host_ip=component_data.host_ip,
        product_id=component_data.product_id,
        created_by=current_user.id
    )

    db.add(new_component)
    await db.commit()
    await db.refresh(new_component)

    return new_component


@router.get("/", response_model=List[ComponentResponse])
async def list_components(
    product_id: Optional[int] = Query(None, description="Filter by product ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all components - visible to all users except guests.
    Can be filtered by product ID.
    """

    query = select(Component)

    if product_id:
        query = query.where(Component.product_id == product_id)

    result = await db.execute(query.order_by(Component.created_at.desc()))
    components = result.scalars().all()

    return components


@router.get("/{component_id}", response_model=ComponentResponse)
async def get_component(
    component_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific component - visible to all users except guests."""

    result = await db.execute(select(Component).where(Component.id == component_id))
    component = result.scalar_one_or_none()

    if not component:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Component not found"
        )

    return component


@router.patch("/{component_id}", response_model=ComponentResponse)
async def update_component(
    component_id: int,
    component_update: ComponentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a component. Only admins and engineers can update components."""

    # Check if user has permission to modify
    if not current_user.is_engineer():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins and engineers can update components"
        )

    result = await db.execute(select(Component).where(Component.id == component_id))
    component = result.scalar_one_or_none()

    if not component:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Component not found"
        )

    # Update fields
    if component_update.name is not None:
        component.name = component_update.name

    if component_update.description is not None:
        component.description = component_update.description

    if component_update.host_ip is not None:
        component.host_ip = component_update.host_ip

    await db.commit()
    await db.refresh(component)

    return component


@router.delete("/{component_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_component(
    component_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a component. Only admins and engineers can delete."""

    # Check if user has permission to delete
    if not current_user.is_engineer():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins and engineers can delete components"
        )

    result = await db.execute(select(Component).where(Component.id == component_id))
    component = result.scalar_one_or_none()

    if not component:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Component not found"
        )

    await db.delete(component)
    await db.commit()

    return None
