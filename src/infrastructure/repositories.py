"""
In-Memory Repository implementations.
For production, replace with PostgreSQL implementations.
Following Open/Closed Principle - open for extension, closed for modification.
"""

from typing import Optional, List, Dict
from abc import ABC
import asyncio

from src.domain.user import User
from src.domain.broker import BrokerAccount
from src.domain.group import Group
from src.domain.ledger import GroupLedger, VirtualPosition


class InMemoryUserRepository:
    """
    In-memory implementation of IUserRepository.
    For demo/testing purposes.
    """

    def __init__(self):
        self._users: Dict[str, User] = {}
        self._email_index: Dict[str, str] = {}  # email -> user_id
        self._lock = asyncio.Lock()

    async def get_by_id(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)

    async def get_by_email(self, email: str) -> Optional[User]:
        user_id = self._email_index.get(email.lower())
        if user_id:
            return self._users.get(user_id)
        return None

    async def save(self, user: User) -> User:
        async with self._lock:
            self._users[user.id] = user
            self._email_index[str(user.email).lower()] = user.id
        return user

    async def delete(self, user_id: str) -> bool:
        async with self._lock:
            if user_id in self._users:
                user = self._users.pop(user_id)
                self._email_index.pop(str(user.email).lower(), None)
                return True
        return False

    async def get_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        users = list(self._users.values())
        return users[offset:offset + limit]

    async def get_children_by_parent_id(self, parent_id: str) -> List[User]:
        """Get all children of a parent"""
        return [u for u in self._users.values() if u.parent_id == parent_id]


class InMemoryBrokerAccountRepository:
    """
    In-memory implementation of IBrokerAccountRepository.
    """

    def __init__(self):
        self._accounts: Dict[str, BrokerAccount] = {}
        self._user_index: Dict[str, List[str]] = {}  # user_id -> [account_ids]
        self._lock = asyncio.Lock()

    async def get_by_id(self, account_id: str) -> Optional[BrokerAccount]:
        return self._accounts.get(account_id)

    async def get_by_user_id(self, user_id: str) -> List[BrokerAccount]:
        account_ids = self._user_index.get(user_id, [])
        return [self._accounts[aid] for aid in account_ids if aid in self._accounts]

    async def save(self, account: BrokerAccount) -> BrokerAccount:
        async with self._lock:
            self._accounts[account.id] = account

            if account.user_id not in self._user_index:
                self._user_index[account.user_id] = []
            if account.id not in self._user_index[account.user_id]:
                self._user_index[account.user_id].append(account.id)

        return account

    async def delete(self, account_id: str) -> bool:
        async with self._lock:
            if account_id in self._accounts:
                account = self._accounts.pop(account_id)
                if account.user_id in self._user_index:
                    self._user_index[account.user_id].remove(account_id)
                return True
        return False

    async def get_all(self) -> List[BrokerAccount]:
        return list(self._accounts.values())


class InMemoryGroupRepository:
    """
    In-memory implementation of IGroupRepository.
    """

    def __init__(self):
        self._groups: Dict[str, Group] = {}
        self._user_index: Dict[str, List[str]] = {}  # user_id -> [group_ids]
        self._lock = asyncio.Lock()

    async def get_by_id(self, group_id: str) -> Optional[Group]:
        return self._groups.get(group_id)

    async def get_by_user_id(self, user_id: str) -> List[Group]:
        group_ids = self._user_index.get(user_id, [])
        return [self._groups[gid] for gid in group_ids if gid in self._groups]

    async def save(self, group: Group) -> Group:
        async with self._lock:
            self._groups[group.id] = group

            # Update user index for all members
            for member in group.members:
                if member.user_id not in self._user_index:
                    self._user_index[member.user_id] = []
                if group.id not in self._user_index[member.user_id]:
                    self._user_index[member.user_id].append(group.id)

        return group

    async def delete(self, group_id: str) -> bool:
        async with self._lock:
            if group_id in self._groups:
                group = self._groups.pop(group_id)
                # Clean up user index
                for member in group.members:
                    if member.user_id in self._user_index:
                        if group_id in self._user_index[member.user_id]:
                            self._user_index[member.user_id].remove(group_id)
                return True
        return False

    async def get_all(self) -> List[Group]:
        return list(self._groups.values())


class InMemoryVirtualLedgerRepository:
    """
    In-memory implementation of IVirtualLedgerRepository.
    """

    def __init__(self):
        self._ledgers: Dict[str, GroupLedger] = {}
        self._group_index: Dict[str, str] = {}  # group_id -> ledger_id
        self._lock = asyncio.Lock()

    async def get_by_id(self, ledger_id: str) -> Optional[GroupLedger]:
        return self._ledgers.get(ledger_id)

    async def get_by_group_id(self, group_id: str) -> Optional[GroupLedger]:
        ledger_id = self._group_index.get(group_id)
        if ledger_id:
            return self._ledgers.get(ledger_id)
        return None

    async def save(self, ledger: GroupLedger) -> GroupLedger:
        async with self._lock:
            self._ledgers[ledger.id] = ledger
            self._group_index[ledger.group_id] = ledger.id
        return ledger

    async def get_user_positions(
        self, user_id: str, group_id: str
    ) -> List[VirtualPosition]:
        ledger = await self.get_by_group_id(group_id)
        if ledger:
            return ledger.get_user_positions(user_id)
        return []

    async def delete(self, ledger_id: str) -> bool:
        async with self._lock:
            if ledger_id in self._ledgers:
                ledger = self._ledgers.pop(ledger_id)
                self._group_index.pop(ledger.group_id, None)
                return True
        return False

    async def get_all(self) -> List[GroupLedger]:
        return list(self._ledgers.values())
