import os
import pymongo
from pymongo import MongoClient
from datetime import datetime
from typing import Optional, Dict, List
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        """Initialize database connection"""
        self.mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        self.database_name = os.getenv('DATABASE_NAME', 'selective_disclosure')
        self.client = None
        self.db = None
        self._connect()
    
    def _connect(self):
        """Establish database connection"""
        try:
            self.client = MongoClient(
                self.mongo_uri,
                serverSelectionTimeoutMS=5000
            )
            self.db = self.client[self.database_name]
            # Test connection
            self.client.server_info()
            logger.info(f"Connected to MongoDB database: {self.database_name}")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            # Fallback to in-memory storage if MongoDB is not available
            self._fallback_mode()
    
    def _fallback_mode(self):
        """Fallback to in-memory storage when MongoDB is not available"""
        logger.warning("MongoDB not available, using in-memory storage")
        self.db = None
        self._memory_store = {
            'documents': [],
            'users': [],
            'keys': {}
        }
    
    def store_document_metadata(self, metadata: Dict) -> bool:
        """Store document metadata in database"""
        try:
            if self.db is not None:
                collection = self.db['documents']
                metadata['created_at'] = datetime.utcnow()
                collection.insert_one(metadata)
                logger.info(f"Document metadata stored: {metadata['document_id']}")
                return True
            else:
                # Fallback to in-memory storage
                self._memory_store['documents'].append(metadata)
                return True
        except Exception as e:
            logger.error(f"Error storing document metadata: {e}")
            return False
    
    def get_document_by_id(self, document_id: str) -> Optional[Dict]:
        """Retrieve document metadata by ID"""
        try:
            if self.db is not None:
                collection = self.db['documents']
                document = collection.find_one({'document_id': document_id})
                if document:
                    document['_id'] = str(document['_id'])  # Convert ObjectId to string
                return document
            else:
                # Fallback to in-memory storage
                for doc in self._memory_store['documents']:
                    if doc.get('document_id') == document_id:
                        return doc
                return None
        except Exception as e:
            logger.error(f"Error retrieving document: {e}")
            return None
    
    def get_document_by_cid(self, cid: str) -> Optional[Dict]:
        """Retrieve document metadata by CID"""
        try:
            if self.db is not None:
                collection = self.db['documents']
                document = collection.find_one({'cid': cid})
                if document:
                    document['_id'] = str(document['_id'])
                return document
            else:
                # Fallback to in-memory storage
                for doc in self._memory_store['documents']:
                    if doc.get('cid') == cid:
                        return doc
                return None
        except Exception as e:
            logger.error(f"Error retrieving document by CID: {e}")
            return None
    
    def update_document(self, document_id: str, updates: Dict) -> bool:
        """Update document metadata"""
        try:
            if self.db is not None:
                collection = self.db['documents']
                updates['updated_at'] = datetime.utcnow()
                result = collection.update_one(
                    {'document_id': document_id},
                    {'$set': updates}
                )
                return result.modified_count > 0
            else:
                # Fallback to in-memory storage
                for doc in self._memory_store['documents']:
                    if doc.get('document_id') == document_id:
                        doc.update(updates)
                        return True
                return False
        except Exception as e:
            logger.error(f"Error updating document: {e}")
            return False
    
    def store_user_metadata(self, user_id: str, metadata: Dict) -> bool:
        """Store or update user metadata"""
        try:
            if self.db is not None:
                collection = self.db['users']
                metadata['user_id'] = user_id
                metadata['updated_at'] = datetime.utcnow()
                collection.update_one(
                    {'user_id': user_id},
                    {'$set': metadata},
                    upsert=True
                )
                return True
            else:
                # Fallback to in-memory storage
                for user in self._memory_store['users']:
                    if user.get('user_id') == user_id:
                        user.update(metadata)
                        return True
                metadata['user_id'] = user_id
                self._memory_store['users'].append(metadata)
                return True
        except Exception as e:
            logger.error(f"Error storing user metadata: {e}")
            return False
    
    def get_user_metadata(self, user_id: str) -> Optional[Dict]:
        """Retrieve user metadata"""
        try:
            if self.db is not None:
                collection = self.db['users']
                user = collection.find_one({'user_id': user_id})
                if user:
                    user['_id'] = str(user['_id'])
                return user
            else:
                # Fallback to in-memory storage
                for user in self._memory_store['users']:
                    if user.get('user_id') == user_id:
                        return user
                return None
        except Exception as e:
            logger.error(f"Error retrieving user: {e}")
            return None
    
    def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            logger.info("Database connection closed")
