"""
PostgreSQL Repository implementations using Supabase.
Replaces InMemory repositories for production.

Following Repository Pattern and Open/Closed Principle.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import asyncpg

from src.domain.user import (
    User, Email, PhoneNumber, UserRole, AccountStatus,
    UserSettings, InvestmentProfile
)
from src.infrastructure.database import DatabasePool


class PostgresUserRepository:
    """
    PostgreSQL implementation of User repository.
    Connected to Supabase database.
    
    Table schema (from users table created earlier):
    - id (UUID PK)
    - email (VARCHAR UNIQUE)
    - password_hash (VARCHAR)
    - full_name (VARCHAR)
    - phone (VARCHAR)
    - role (VARCHAR)
    - date_of_birth (DATE)
    - avatar_url (TEXT)
    - bio (TEXT)
    - parent_id (UUID FK)
    - status (VARCHAR)
    - settings (JSONB)
    - investment_profile (JSONB)
    - email_verified (BOOLEAN)
    - phone_verified (BOOLEAN)
    - last_login_at (TIMESTAMPTZ)
    - created_at (TIMESTAMPTZ)
    - updated_at (TIMESTAMPTZ)
    """
    
    def __init__(self, db_pool: DatabasePool):
        self._db = db_pool
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        async with self._db.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT id, email, password_hash, full_name, phone, role, 
                       date_of_birth, avatar_url, bio, parent_id, status,
                       settings, investment_profile, email_verified, phone_verified,
                       last_login_at, created_at, updated_at
                FROM users 
                WHERE id = $1
                """,
                user_id
            )
            if row:
                return self._row_to_user(row)
            return None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        async with self._db.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT id, email, password_hash, full_name, phone, role,
                       date_of_birth, avatar_url, bio, parent_id, status,
                       settings, investment_profile, email_verified, phone_verified,
                       last_login_at, created_at, updated_at
                FROM users 
                WHERE LOWER(email) = LOWER($1)
                """,
                email
            )
            if row:
                return self._row_to_user(row)
            return None
    
    async def save(self, user: User) -> User:
        """Save or update user"""
        async with self._db.acquire() as conn:
            # Check if user exists
            exists = await conn.fetchval(
                "SELECT 1 FROM users WHERE id = $1",
                user.id
            )
            
            settings_json = json.dumps(user.settings.to_dict())
            profile_json = json.dumps(user.investment_profile.to_dict())
            
            if exists:
                # Update existing user
                await conn.execute(
                    """
                    UPDATE users SET
                        email = $2,
                        password_hash = $3,
                        full_name = $4,
                        phone = $5,
                        role = $6,
                        date_of_birth = $7,
                        avatar_url = $8,
                        bio = $9,
                        parent_id = $10,
                        status = $11,
                        settings = $12::jsonb,
                        investment_profile = $13::jsonb,
                        email_verified = $14,
                        phone_verified = $15,
                        last_login_at = $16,
                        updated_at = NOW()
                    WHERE id = $1
                    """,
                    user.id,
                    str(user.email),
                    user.password_hash,
                    user.full_name,
                    str(user.phone) if user.phone else None,
                    user.role.value,
                    user.date_of_birth.date() if user.date_of_birth else None,
                    user.avatar_url,
                    user.bio,
                    user.parent_id,
                    user.status.value,
                    settings_json,
                    profile_json,
                    user.email_verified,
                    user.phone_verified,
                    user.last_login_at,
                )
            else:
                # Insert new user
                await conn.execute(
                    """
                    INSERT INTO users (
                        id, email, password_hash, full_name, phone, role,
                        date_of_birth, avatar_url, bio, parent_id, status,
                        settings, investment_profile, email_verified, phone_verified,
                        last_login_at, created_at, updated_at
                    ) VALUES (
                        $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11,
                        $12::jsonb, $13::jsonb, $14, $15, $16, NOW(), NOW()
                    )
                    """,
                    user.id,
                    str(user.email),
                    user.password_hash,
                    user.full_name,
                    str(user.phone) if user.phone else None,
                    user.role.value,
                    user.date_of_birth.date() if user.date_of_birth else None,
                    user.avatar_url,
                    user.bio,
                    user.parent_id,
                    user.status.value,
                    settings_json,
                    profile_json,
                    user.email_verified,
                    user.phone_verified,
                    user.last_login_at,
                )
        
        return user
    
    async def delete(self, user_id: str) -> bool:
        """Delete user by ID"""
        async with self._db.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM users WHERE id = $1",
                user_id
            )
            return result == "DELETE 1"
    
    async def get_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        """Get all users with pagination"""
        async with self._db.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, email, password_hash, full_name, phone, role,
                       date_of_birth, avatar_url, bio, parent_id, status,
                       settings, investment_profile, email_verified, phone_verified,
                       last_login_at, created_at, updated_at
                FROM users 
                ORDER BY created_at DESC
                LIMIT $1 OFFSET $2
                """,
                limit, offset
            )
            return [self._row_to_user(row) for row in rows]
    
    async def get_children_by_parent_id(self, parent_id: str) -> List[User]:
        """Get all children of a parent"""
        async with self._db.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, email, password_hash, full_name, phone, role,
                       date_of_birth, avatar_url, bio, parent_id, status,
                       settings, investment_profile, email_verified, phone_verified,
                       last_login_at, created_at, updated_at
                FROM users 
                WHERE parent_id = $1
                ORDER BY created_at DESC
                """,
                parent_id
            )
            return [self._row_to_user(row) for row in rows]
    
    async def search(
        self, 
        query: str, 
        role: Optional[UserRole] = None,
        status: Optional[AccountStatus] = None,
        limit: int = 20
    ) -> List[User]:
        """Search users by name or email"""
        async with self._db.acquire() as conn:
            sql = """
                SELECT id, email, password_hash, full_name, phone, role,
                       date_of_birth, avatar_url, bio, parent_id, status,
                       settings, investment_profile, email_verified, phone_verified,
                       last_login_at, created_at, updated_at
                FROM users 
                WHERE (LOWER(full_name) LIKE LOWER($1) OR LOWER(email) LIKE LOWER($1))
            """
            params = [f"%{query}%"]
            param_idx = 2
            
            if role:
                sql += f" AND role = ${param_idx}"
                params.append(role.value)
                param_idx += 1
            
            if status:
                sql += f" AND status = ${param_idx}"
                params.append(status.value)
                param_idx += 1
            
            sql += f" ORDER BY full_name LIMIT ${param_idx}"
            params.append(limit)
            
            rows = await conn.fetch(sql, *params)
            return [self._row_to_user(row) for row in rows]
    
    async def count(self, role: Optional[UserRole] = None) -> int:
        """Count total users"""
        async with self._db.acquire() as conn:
            if role:
                return await conn.fetchval(
                    "SELECT COUNT(*) FROM users WHERE role = $1",
                    role.value
                )
            return await conn.fetchval("SELECT COUNT(*) FROM users")
    
    def _row_to_user(self, row: asyncpg.Record) -> User:
        """Convert database row to User entity"""
        # Parse phone number
        phone = None
        if row["phone"]:
            phone_str = row["phone"]
            if phone_str.startswith("+84"):
                phone = PhoneNumber(value=phone_str[3:], country_code="+84")
            else:
                phone = PhoneNumber(value=phone_str)
        
        # Parse date of birth
        dob = None
        if row["date_of_birth"]:
            dob = datetime.combine(row["date_of_birth"], datetime.min.time())
        
        # Create user
        user = User(
            id=str(row["id"]),
            email=Email(row["email"]),
            full_name=row["full_name"],
            role=UserRole(row["role"]) if row["role"] else UserRole.ADULT,
            phone=phone,
            date_of_birth=dob,
            parent_id=str(row["parent_id"]) if row["parent_id"] else None,
            avatar_url=row["avatar_url"],
            bio=row["bio"],
        )
        
        # Set additional fields
        user._status = AccountStatus(row["status"]) if row["status"] else AccountStatus.PENDING_VERIFICATION
        user._password_hash = row["password_hash"]
        user._email_verified = row["email_verified"] or False
        user._phone_verified = row["phone_verified"] or False
        user._last_login_at = row["last_login_at"]
        
        # Parse settings
        if row["settings"]:
            settings_data = row["settings"] if isinstance(row["settings"], dict) else json.loads(row["settings"])
            user._settings = UserSettings.from_dict(settings_data)
        
        # Parse investment profile
        if row["investment_profile"]:
            profile_data = row["investment_profile"] if isinstance(row["investment_profile"], dict) else json.loads(row["investment_profile"])
            user._investment_profile = InvestmentProfile.from_dict(profile_data)
        
        # Override timestamps from DB
        if row["created_at"]:
            user._created_at = row["created_at"]
        if row["updated_at"]:
            user._updated_at = row["updated_at"]
        
        return user
