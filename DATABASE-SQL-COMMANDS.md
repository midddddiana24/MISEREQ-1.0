# MISEREQ database SQL commands ? client copy

Prepared 2026-10-18 by Codex. This package covers the **one MISEREQ application database and all 29 tables**. It does not export unrelated MySQL databases, system accounts, or server privileges.

## What is included

`MISEREQ-EMPTY-SCHEMA.sql` is the existing schema snapshot exported on **2026-10-12**, packaged on October 18. It has 29 table definitions and 67 Laravel migration registry records. The registry names match all 67 migration files currently in the checkout. There are **no application users, requests, messages, settings, uploaded files, or passwords in this export**. Migration-name parity does not prove that a migration file was never edited after the snapshot.

Use the standalone `.sql` file for import. The complete same SQL is reproduced at the end of this Markdown file for review. It was previously tested on local MariaDB; import compatibility with the client's specific MySQL/Wasmer environment still needs verification. This is a fresh installation, not a transfer of existing campus records. The Laravel source code is delivered separately.

## 1. Create a fresh database locally

In phpMyAdmin or a MySQL console, first inspect the existing databases. Do not overwrite an existing campus database.

```sql
SHOW DATABASES;
CREATE DATABASE mis_service_request
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mis_service_request;
SELECT DATABASE() AS selected_database;
```

If `CREATE DATABASE` says the name already exists, stop and confirm whether it is a new empty database or an existing installation. This guide deliberately has no DROP/TRUNCATE command.

On managed hosting such as Wasmer, create/select the provider's database instead; its name may differ and CREATE DATABASE permission may be unavailable. Set Laravel's `DB_DATABASE` to that exact name. Wasmer's injected `DB_NAME` is not automatically read by this checkout's MySQL configuration.

## 2. Import the tables

**phpMyAdmin/Adminer:** select the new database, choose Import, select `MISEREQ-EMPTY-SCHEMA.sql`, and execute once. Stop on errors; do not keep importing into a partially created database.

**XAMPP console alternative:** replace the account name with the client's database account. `--password` prompts without placing the password in the command.

```powershell
& 'C:\xampp_rescue\mysql\bin\mysql.exe' --host=127.0.0.1 --port=3306 --user=CLIENT_DB_USER --password
```

Inside that MySQL console, run:

```sql
USE mis_service_request;
SOURCE C:/Users/rober/Desktop/MISEREQ-CLIENT-HANDOFF-2026-10-18/MISEREQ-EMPTY-SCHEMA.sql;
```

Change the SOURCE path on the client's machine. Do not paste the Markdown headings or code fences into SQL. Do not import both the `.sql` file and its Markdown copy.

## 3. Verify the import

```sql
SELECT DATABASE() AS selected_database;
SHOW TABLES;
SELECT COUNT(*) AS table_count
FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE';
SELECT COUNT(*) AS migrations_recorded FROM migrations;
SELECT COUNT(*) AS users FROM users;
SELECT COUNT(*) AS service_requests FROM service_requests;
SELECT COUNT(*) AS incident_reports FROM ict_incident_reports;
SELECT COUNT(*) AS maintenance_checklists FROM preventive_maintenance_checklists;
```

Expected fresh counts: **29 tables, 67 migration rows, and zero users/requests/incidents/checklists**. The SQL has no CREATE DATABASE or USE statement, so the selected database matters.

Read-only structure inspection:

```sql
DESCRIBE users;
DESCRIBE service_requests;
SHOW CREATE TABLE preventive_maintenance_checklists;
SELECT table_name, engine, table_collation
FROM information_schema.tables
WHERE table_schema = DATABASE()
ORDER BY table_name;
```

## 4. Back up a populated client database

Prefer the application's password-confirmed **Admin ? Settings ? System Operations ? Create Backup** action: its verified archive includes the database and protected uploads. Backups are manual; create them regularly and copy them to protected off-site storage.

If a database-only SQL export is needed, create a protected backup folder and use the client's actual database name/account:

```powershell
& 'C:\xampp_rescue\mysql\bin\mysqldump.exe' --host=127.0.0.1 --port=3306 --user=CLIENT_DB_USER --password --single-transaction --routines --triggers --events --default-character-set=utf8mb4 --result-file=C:\MISEREQ-Backups\misereq-data.sql mis_service_request
```

The result file contains private client data. Keep it out of GitHub and web-accessible folders. This SQL dump does not include uploaded files; preserve the protected storage folders too. Test a restore in a separate empty database before relying on an export. Do not restore over the running campus database as an installation shortcut.

## All application tables

| Table                               | Purpose                               |
| ----------------------------------- | ------------------------------------- |
| `admin_activity_logs`               | Administrator audit trail             |
| `admin_device_challenges`           | Administrator device challenges       |
| `cache`                             | Shared cache entries                  |
| `cache_locks`                       | Cache and scheduler locks             |
| `clarification_attachments`         | Clarification attachment metadata     |
| `failed_jobs`                       | Failed queue jobs                     |
| `file_upload_logs`                  | Upload audit records                  |
| `ict_incident_reports`              | ICT incident reports                  |
| `job_batches`                       | Queue job batches                     |
| `jobs`                              | Pending background jobs               |
| `login_attempts`                    | Login attempt history                 |
| `message_attachments`               | Message attachment metadata           |
| `messages`                          | User/admin conversations and messages |
| `migrations`                        | Applied Laravel migrations            |
| `notifications`                     | Password reuse history                |
| `password_history`                  | Password-reset tokens                 |
| `password_reset_tokens`             | Preventive maintenance checklists     |
| `preventive_maintenance_checklists` | Request status history                |
| `request_status_logs`               | Service request attachment metadata   |
| `service_request_attachments`       | Clarification questions and answers   |
| `service_request_clarifications`    | Saved request drafts                  |
| `service_request_drafts`            | Service requests                      |
| `service_requests`                  | Laravel database sessions             |
| `sessions`                          | System settings                       |
| `settings`                          | Technician records                    |
| `technicians`                       | Trusted administrator devices         |
| `trusted_admin_devices`             | Application session tracking          |
| `user_sessions`                     | User accounts and security settings   |

## Complete schema SQL

The following is the full shipped snapshot, without truncation. Execute it once in a new empty selected database.

```sql

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `admin_activity_logs` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_id` bigint(20) unsigned DEFAULT NULL,
  `actor_id` bigint(20) unsigned DEFAULT NULL,
  `action` varchar(80) NOT NULL,
  `description` text NOT NULL,
  `old_values` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`old_values`)),
  `new_values` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`new_values`)),
  `ip_address` varchar(45) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `admin_activity_logs_service_request_id_created_at_index` (`service_request_id`,`created_at`),
  KEY `admin_activity_logs_actor_id_created_at_index` (`actor_id`,`created_at`),
  CONSTRAINT `admin_activity_logs_actor_id_foreign` FOREIGN KEY (`actor_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `admin_activity_logs_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `admin_device_challenges` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `public_id` char(36) NOT NULL,
  `user_id` bigint(20) unsigned NOT NULL,
  `session_id` varchar(120) DEFAULT NULL,
  `code_hash` varchar(255) NOT NULL,
  `device_name` varchar(255) DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text DEFAULT NULL,
  `expires_at` datetime NOT NULL,
  `approved_at` timestamp NULL DEFAULT NULL,
  `denied_at` timestamp NULL DEFAULT NULL,
  `approved_by` bigint(20) unsigned DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `admin_device_challenges_public_id_unique` (`public_id`),
  KEY `admin_device_challenges_approved_by_foreign` (`approved_by`),
  KEY `admin_device_challenges_user_id_expires_at_index` (`user_id`,`expires_at`),
  KEY `admin_device_challenges_session_id_index` (`session_id`),
  CONSTRAINT `admin_device_challenges_approved_by_foreign` FOREIGN KEY (`approved_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `admin_device_challenges_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `cache` (
  `key` varchar(255) NOT NULL,
  `value` mediumtext NOT NULL,
  `expiration` int(11) NOT NULL,
  PRIMARY KEY (`key`),
  KEY `cache_expiration_index` (`expiration`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `cache_locks` (
  `key` varchar(255) NOT NULL,
  `owner` varchar(255) NOT NULL,
  `expiration` int(11) NOT NULL,
  PRIMARY KEY (`key`),
  KEY `cache_locks_expiration_index` (`expiration`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `clarification_attachments` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_clarification_id` bigint(20) unsigned NOT NULL,
  `uploaded_by` bigint(20) unsigned DEFAULT NULL,
  `path` varchar(255) NOT NULL,
  `original_name` varchar(255) NOT NULL,
  `mime_type` varchar(255) DEFAULT NULL,
  `size` bigint(20) unsigned NOT NULL DEFAULT 0,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `clarification_uploader_fk` (`uploaded_by`),
  KEY `clarification_attachment_parent_idx` (`service_request_clarification_id`),
  CONSTRAINT `clarification_parent_fk` FOREIGN KEY (`service_request_clarification_id`) REFERENCES `service_request_clarifications` (`id`) ON DELETE CASCADE,
  CONSTRAINT `clarification_uploader_fk` FOREIGN KEY (`uploaded_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `failed_jobs` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `uuid` varchar(255) NOT NULL,
  `connection` text NOT NULL,
  `queue` text NOT NULL,
  `payload` longtext NOT NULL,
  `exception` longtext NOT NULL,
  `failed_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `failed_jobs_uuid_unique` (`uuid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `file_upload_logs` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `original_filename` varchar(255) NOT NULL,
  `stored_filename` varchar(255) NOT NULL,
  `file_path` varchar(255) NOT NULL,
  `file_size` bigint(20) NOT NULL,
  `mime_type` varchar(100) NOT NULL,
  `category` varchar(100) NOT NULL DEFAULT 'general',
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text DEFAULT NULL,
  `metadata` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`metadata`)),
  `is_archived` tinyint(1) NOT NULL DEFAULT 0,
  `download_count` int(11) NOT NULL DEFAULT 0,
  `last_downloaded_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `file_upload_logs_stored_filename_unique` (`stored_filename`),
  KEY `file_upload_logs_user_id_index` (`user_id`),
  KEY `file_upload_logs_category_index` (`category`),
  KEY `file_upload_logs_created_at_index` (`created_at`),
  KEY `file_upload_logs_is_archived_index` (`is_archived`),
  CONSTRAINT `file_upload_logs_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ict_incident_reports` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned DEFAULT NULL,
  `service_request_id` bigint(20) unsigned DEFAULT NULL,
  `document_number` varchar(255) NOT NULL,
  `reported_by` varchar(255) NOT NULL,
  `id_number` varchar(100) DEFAULT NULL,
  `department` varchar(255) DEFAULT NULL,
  `requester_position` varchar(255) DEFAULT NULL,
  `reporter_email` varchar(255) DEFAULT NULL,
  `reporter_phone` varchar(50) DEFAULT NULL,
  `reporter_signature` text DEFAULT NULL,
  `received_by` varchar(255) DEFAULT NULL,
  `received_date` date DEFAULT NULL,
  `received_time` time DEFAULT NULL,
  `date_of_incident` date NOT NULL,
  `time_of_incident` time DEFAULT NULL,
  `nature_of_incident` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`nature_of_incident`)),
  `nature_others` varchar(255) DEFAULT NULL,
  `details_of_incident` text DEFAULT NULL,
  `action_plan` text DEFAULT NULL,
  `remarks` text DEFAULT NULL,
  `inspected_by_name` varchar(255) DEFAULT NULL,
  `inspected_by_role` varchar(255) DEFAULT NULL,
  `inspected_by_signature` text DEFAULT NULL,
  `noted_by_name` varchar(255) DEFAULT NULL,
  `noted_by_role` varchar(255) DEFAULT NULL,
  `noted_by_signature` text DEFAULT NULL,
  `updo_director_name` varchar(255) DEFAULT NULL,
  `updo_director_signature` text DEFAULT NULL,
  `acknowledged_by_name` varchar(255) DEFAULT NULL,
  `acknowledged_by_role` varchar(255) DEFAULT NULL,
  `acknowledged_by_signature` text DEFAULT NULL,
  `status` varchar(255) NOT NULL DEFAULT 'open',
  `archived_at` timestamp NULL DEFAULT NULL,
  `archived_by` bigint(20) unsigned DEFAULT NULL,
  `archive_reason` text DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  `deleted_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ict_incident_reports_document_number_unique` (`document_number`),
  KEY `ict_incident_reports_user_id_foreign` (`user_id`),
  KEY `ict_incident_reports_service_request_id_foreign` (`service_request_id`),
  KEY `ict_incident_reports_archived_by_foreign` (`archived_by`),
  CONSTRAINT `ict_incident_reports_archived_by_foreign` FOREIGN KEY (`archived_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `ict_incident_reports_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE SET NULL,
  CONSTRAINT `ict_incident_reports_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `job_batches` (
  `id` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `total_jobs` int(11) NOT NULL,
  `pending_jobs` int(11) NOT NULL,
  `failed_jobs` int(11) NOT NULL,
  `failed_job_ids` longtext NOT NULL,
  `options` mediumtext DEFAULT NULL,
  `cancelled_at` int(11) DEFAULT NULL,
  `created_at` int(11) NOT NULL,
  `finished_at` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `jobs` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `queue` varchar(255) NOT NULL,
  `payload` longtext NOT NULL,
  `attempts` tinyint(3) unsigned NOT NULL,
  `reserved_at` int(10) unsigned DEFAULT NULL,
  `available_at` int(10) unsigned NOT NULL,
  `created_at` int(10) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `jobs_queue_index` (`queue`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `login_attempts` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `username` varchar(255) NOT NULL,
  `ip_address` varchar(255) NOT NULL,
  `user_agent` text DEFAULT NULL,
  `device_info` varchar(255) DEFAULT 'Unknown Device',
  `success` tinyint(1) NOT NULL DEFAULT 0,
  `failure_reason` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `login_attempts_username_created_at_index` (`username`,`created_at`),
  KEY `login_attempts_ip_address_created_at_index` (`ip_address`,`created_at`),
  KEY `login_attempts_username_index` (`username`),
  KEY `login_attempts_ip_address_index` (`ip_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `message_attachments` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `message_id` bigint(20) unsigned NOT NULL,
  `uploaded_by` bigint(20) unsigned DEFAULT NULL,
  `path` varchar(255) NOT NULL,
  `original_name` varchar(255) NOT NULL,
  `mime_type` varchar(255) DEFAULT NULL,
  `size` bigint(20) unsigned NOT NULL DEFAULT 0,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `message_attachments_message_id_foreign` (`message_id`),
  KEY `message_attachments_uploaded_by_foreign` (`uploaded_by`),
  CONSTRAINT `message_attachments_message_id_foreign` FOREIGN KEY (`message_id`) REFERENCES `messages` (`id`) ON DELETE CASCADE,
  CONSTRAINT `message_attachments_uploaded_by_foreign` FOREIGN KEY (`uploaded_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `messages` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_id` bigint(20) unsigned NOT NULL,
  `sender_id` bigint(20) unsigned NOT NULL,
  `message` text NOT NULL,
  `is_admin` tinyint(1) NOT NULL DEFAULT 0,
  `read_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `messages_service_request_id_index` (`service_request_id`),
  KEY `messages_sender_id_index` (`sender_id`),
  KEY `messages_is_admin_index` (`is_admin`),
  KEY `messages_read_at_index` (`read_at`),
  KEY `messages_request_cursor_index` (`service_request_id`,`id`),
  KEY `messages_request_unread_index` (`service_request_id`,`is_admin`,`read_at`),
  CONSTRAINT `messages_sender_id_foreign` FOREIGN KEY (`sender_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `messages_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `migrations` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `migration` varchar(255) NOT NULL,
  `batch` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=68 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

INSERT INTO `migrations` VALUES (1,'0001_01_01_000000_create_users_table',1),(2,'2025_02_07_000001_add_security_features_to_users_table',1),(3,'2025_02_07_000002_create_login_attempts_table',1),(4,'2025_02_07_000003_create_password_history_table',1),(5,'2025_02_07_000004_create_file_upload_logs_table',1),(6,'2025_12_07_000000_create_service_requests_table',1),(7,'2025_12_14_095600_add_role_to_users_table',1),(8,'2025_12_15_033609_create_sessions_table',1),(9,'2025_12_15_034902_remove_full_name_from_users_table',1),(10,'2025_12_15_115043_create_request_status_logs_table',1),(11,'2025_12_16_023051_add_status_column_to_service_requests',1),(12,'2025_12_16_073108_add_is_admin_to_users_table',1),(13,'2025_12_16_074256_update_users_table_structure',1),(14,'2025_12_16_074455_add_full_name_to_users',1),(15,'2025_12_16_090639_add_priority_to_service_requests_table',1),(16,'2025_12_18_000001_add_missing_columns_to_service_requests_table',1),(17,'2025_12_18_000002_make_office_nullable_in_service_requests',1),(18,'2025_12_18_000003_make_services_nullable_in_service_requests',1),(19,'2025_12_19_080000_add_category_to_service_requests_table',1),(20,'2025_12_19_083900_add_attachment_to_service_requests_table',1),(21,'2026_02_21_000_create_technicians_table',1),(22,'2026_02_21_001_add_technician_assignment_to_service_requests',1),(23,'2026_02_21_002_create_messages_table',1),(24,'2026_02_21_add_admin_creation_fields_to_service_requests',1),(25,'2026_02_21_add_technician_assignment_to_service_requests',1),(26,'2026_02_21_create_notifications_table',1),(27,'2026_02_22_000_add_email_to_technicians_table',1),(28,'2026_02_22_add_technician_assigned_to_notification_type_enum',1),(29,'2026_02_22_make_user_id_nullable_in_notifications',1),(30,'2026_02_22_update_status_enums',1),(31,'2026_02_27_000001_create_settings_table',1),(32,'2026_02_28_000001_add_notification_preferences_to_users',1),(33,'2026_02_28_000001_make_description_phone_nullable',1),(34,'2026_03_27_000001_add_device_info_to_login_attempts',1),(35,'2026_04_01_add_job_assignment_to_technicians',1),(36,'2026_04_02_add_checkbox_status_to_service_requests',1),(37,'2026_04_02_remove_on_hold_status',1),(38,'2026_06_17_000001_create_ict_incident_reports_table',1),(39,'2026_06_17_000002_create_preventive_maintenance_checklists_table',1),(40,'2026_06_23_000001_add_other_ict_checks_to_preventive_maintenance_checklists',2),(41,'2026_07_16_000001_add_client_workflow_features',2),(42,'2026_07_17_000001_add_admin_workflow_features',3),(43,'2026_07_17_000002_make_technician_job_assignment_flexible',4),(44,'2026_07_18_000001_add_client_admin_communication_features',5),(45,'2026_07_18_000002_add_linked_record_notification_support',6),(46,'2026_07_18_000003_add_workflow_safety_features',7),(47,'2026_07_19_000001_allow_standalone_record_notifications',8),(48,'2026_07_19_000002_add_admin_safety_fields',9),(49,'2026_07_19_000003_sync_admin_role_flags',10),(50,'2026_07_20_000001_harden_identity_and_admin_lifecycle',11),(51,'2026_07_20_000002_add_laravel_email_verification_timestamp',12),(52,'2026_07_20_000003_link_incidents_to_preventive_maintenance',13),(53,'2026_07_20_000004_backfill_incident_maintenance_links',14),(54,'2026_07_20_000005_add_updo_director_to_incident_reports',15),(55,'2026_07_23_000001_add_messenger_reliability_features',16),(56,'2026_07_24_000001_add_client_security_center_features',17),(57,'2026_07_24_000002_expand_two_factor_recovery_code_storage',18),(58,'2026_07_26_000001_create_password_reset_tokens_table',19),(59,'2026_07_26_000002_create_cache_and_queue_tables',20),(60,'2026_07_30_000001_add_account_recovery_and_admin_devices',21),(61,'2026_07_30_000002_stabilize_admin_device_challenge_expiry',21),(62,'2026_07_30_000001_detach_preventive_maintenance_from_incidents',22),(63,'2026_09_11_000001_add_missing_foreign_key_indexes',23),(64,'2026_09_12_000001_add_user_id_to_service_requests',24),(65,'2026_09_12_000002_reconcile_service_requests_schema_drift',24),(66,'2026_09_13_000001_add_version_to_service_requests_table',25),(67,'2026_09_30_000001_add_failed_login_window_to_users',26);
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `notifications` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_id` bigint(20) unsigned DEFAULT NULL,
  `user_id` bigint(20) unsigned DEFAULT NULL,
  `recipient_email` varchar(255) NOT NULL,
  `notification_type` enum('status_update','request_created','request_completed','request_rejected','technician_assigned','clarification_requested','client_update','target_date_updated','visit_scheduled','incident_report_update','maintenance_update','admin_action_required','security_alert') NOT NULL,
  `subject` varchar(255) NOT NULL,
  `message` text NOT NULL,
  `action_url` varchar(255) DEFAULT NULL,
  `status` enum('pending','sent','failed') NOT NULL DEFAULT 'pending',
  `response` text DEFAULT NULL,
  `sent_at` timestamp NULL DEFAULT NULL,
  `read_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `notifications_user_id_index` (`user_id`),
  KEY `notifications_service_request_id_index` (`service_request_id`),
  KEY `notifications_status_index` (`status`),
  KEY `notifications_created_at_index` (`created_at`),
  KEY `notifications_read_at_index` (`read_at`),
  CONSTRAINT `notifications_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE SET NULL,
  CONSTRAINT `notifications_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `password_history` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `changed_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `password_history_user_id_index` (`user_id`),
  CONSTRAINT `password_history_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `password_reset_tokens` (
  `email` varchar(255) NOT NULL,
  `token` varchar(255) NOT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `preventive_maintenance_checklists` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned DEFAULT NULL,
  `service_request_id` bigint(20) unsigned DEFAULT NULL,
  `incident_report_id` bigint(20) unsigned DEFAULT NULL,
  `control_number` varchar(255) NOT NULL,
  `property_number` varchar(100) DEFAULT NULL,
  `date_inspected` date DEFAULT NULL,
  `system_owner` varchar(255) NOT NULL,
  `office_department` varchar(255) DEFAULT NULL,
  `ict_type` varchar(255) DEFAULT NULL,
  `computer_type` varchar(255) DEFAULT NULL,
  `other_ict_type` varchar(100) DEFAULT NULL,
  `other_ict_specify` varchar(255) DEFAULT NULL,
  `other_ict_checks` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`other_ict_checks`)),
  `hardware_checks` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`hardware_checks`)),
  `software_checks` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`software_checks`)),
  `info_systems_checks` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`info_systems_checks`)),
  `info_system_name` varchar(255) DEFAULT NULL,
  `findings` text DEFAULT NULL,
  `recommendations` text DEFAULT NULL,
  `inspected_by_name` varchar(255) DEFAULT NULL,
  `inspected_by_role` varchar(255) DEFAULT NULL,
  `inspected_by_signature` text DEFAULT NULL,
  `noted_by_name` varchar(255) DEFAULT NULL,
  `noted_by_role` varchar(255) DEFAULT NULL,
  `noted_by_signature` text DEFAULT NULL,
  `acknowledged_by_name` varchar(255) DEFAULT NULL,
  `acknowledged_by_role` varchar(255) DEFAULT NULL,
  `acknowledged_by_signature` text DEFAULT NULL,
  `status` varchar(255) NOT NULL DEFAULT 'pending',
  `archived_at` timestamp NULL DEFAULT NULL,
  `archived_by` bigint(20) unsigned DEFAULT NULL,
  `archive_reason` text DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  `deleted_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `preventive_maintenance_checklists_control_number_unique` (`control_number`),
  UNIQUE KEY `preventive_maintenance_checklists_incident_report_id_unique` (`incident_report_id`),
  KEY `preventive_maintenance_checklists_user_id_foreign` (`user_id`),
  KEY `preventive_maintenance_checklists_service_request_id_foreign` (`service_request_id`),
  KEY `preventive_maintenance_checklists_archived_by_foreign` (`archived_by`),
  CONSTRAINT `preventive_maintenance_checklists_archived_by_foreign` FOREIGN KEY (`archived_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `preventive_maintenance_checklists_incident_report_id_foreign` FOREIGN KEY (`incident_report_id`) REFERENCES `ict_incident_reports` (`id`) ON DELETE SET NULL,
  CONSTRAINT `preventive_maintenance_checklists_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE SET NULL,
  CONSTRAINT `preventive_maintenance_checklists_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `request_status_logs` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_id` bigint(20) unsigned NOT NULL,
  `status` enum('submitted','pending','processing','awaiting_requester_info','awaiting_confirmation','completed','closed','reopened','escalated','cancelled','rejected') NOT NULL,
  `remarks` text DEFAULT NULL,
  `updated_by` bigint(20) unsigned DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `request_status_logs_service_request_id_foreign` (`service_request_id`),
  KEY `request_status_logs_updated_by_foreign` (`updated_by`),
  CONSTRAINT `request_status_logs_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE CASCADE,
  CONSTRAINT `request_status_logs_updated_by_foreign` FOREIGN KEY (`updated_by`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `service_request_attachments` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_id` bigint(20) unsigned NOT NULL,
  `uploaded_by` bigint(20) unsigned DEFAULT NULL,
  `path` varchar(255) NOT NULL,
  `original_name` varchar(255) NOT NULL,
  `mime_type` varchar(255) DEFAULT NULL,
  `size` bigint(20) unsigned NOT NULL DEFAULT 0,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `service_request_attachments_uploaded_by_foreign` (`uploaded_by`),
  KEY `service_request_attachments_service_request_id_created_at_index` (`service_request_id`,`created_at`),
  CONSTRAINT `service_request_attachments_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE CASCADE,
  CONSTRAINT `service_request_attachments_uploaded_by_foreign` FOREIGN KEY (`uploaded_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `service_request_clarifications` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `service_request_id` bigint(20) unsigned NOT NULL,
  `asked_by` bigint(20) unsigned DEFAULT NULL,
  `question` text NOT NULL,
  `answered_by` bigint(20) unsigned DEFAULT NULL,
  `answer` text DEFAULT NULL,
  `answered_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `service_request_clarifications_asked_by_foreign` (`asked_by`),
  KEY `service_request_clarifications_answered_by_foreign` (`answered_by`),
  KEY `sr_clarifications_answered_idx` (`service_request_id`,`answered_at`),
  CONSTRAINT `service_request_clarifications_answered_by_foreign` FOREIGN KEY (`answered_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_request_clarifications_asked_by_foreign` FOREIGN KEY (`asked_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_request_clarifications_service_request_id_foreign` FOREIGN KEY (`service_request_id`) REFERENCES `service_requests` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `service_request_drafts` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `form_type` varchar(255) NOT NULL DEFAULT 'service_request',
  `payload` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`payload`)),
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `service_request_drafts_user_id_form_type_unique` (`user_id`,`form_type`),
  CONSTRAINT `service_request_drafts_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `service_requests` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `version` bigint(20) unsigned NOT NULL DEFAULT 0,
  `control_number` varchar(255) DEFAULT NULL,
  `user_id` bigint(20) unsigned DEFAULT NULL,
  `requester_name` varchar(255) DEFAULT NULL,
  `requestor_name` varchar(255) DEFAULT NULL,
  `department` varchar(255) DEFAULT NULL,
  `office_location` varchar(255) DEFAULT NULL,
  `contact_number` varchar(255) DEFAULT NULL,
  `phone_local_no` varchar(255) DEFAULT NULL,
  `date_of_request` date DEFAULT NULL,
  `time_of_request` time DEFAULT NULL,
  `network_new_computer` tinyint(1) NOT NULL DEFAULT 0,
  `network_new_printer` tinyint(1) NOT NULL DEFAULT 0,
  `network_data_request` tinyint(1) NOT NULL DEFAULT 0,
  `network_new_telephone` tinyint(1) NOT NULL DEFAULT 0,
  `network_change_telephone` tinyint(1) NOT NULL DEFAULT 0,
  `network_move_location` tinyint(1) NOT NULL DEFAULT 0,
  `network_others` varchar(255) DEFAULT NULL,
  `ict_troubleshoot_pc` tinyint(1) NOT NULL DEFAULT 0,
  `ict_troubleshoot_printer` tinyint(1) NOT NULL DEFAULT 0,
  `ict_troubleshoot_telephone` tinyint(1) NOT NULL DEFAULT 0,
  `ict_hardware_install` tinyint(1) NOT NULL DEFAULT 0,
  `ict_software_install` tinyint(1) NOT NULL DEFAULT 0,
  `ict_procurement` tinyint(1) NOT NULL DEFAULT 0,
  `ict_others` varchar(255) DEFAULT NULL,
  `ict_property_no` varchar(255) DEFAULT NULL,
  `mis_new_user` tinyint(1) NOT NULL DEFAULT 0,
  `mis_reset_password` tinyint(1) NOT NULL DEFAULT 0,
  `mis_software_problem` tinyint(1) NOT NULL DEFAULT 0,
  `mis_data_repair` tinyint(1) NOT NULL DEFAULT 0,
  `mis_request_copy_data` tinyint(1) NOT NULL DEFAULT 0,
  `mis_grant_privilege` tinyint(1) NOT NULL DEFAULT 0,
  `mis_others` varchar(255) DEFAULT NULL,
  `web_new_email` tinyint(1) NOT NULL DEFAULT 0,
  `web_reset_email` tinyint(1) NOT NULL DEFAULT 0,
  `web_tarpaulin` tinyint(1) NOT NULL DEFAULT 0,
  `web_photo_video` tinyint(1) NOT NULL DEFAULT 0,
  `web_website_update` tinyint(1) NOT NULL DEFAULT 0,
  `web_request_multimedia` tinyint(1) NOT NULL DEFAULT 0,
  `web_others` varchar(255) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `assigned_to` varchar(255) DEFAULT NULL,
  `responded_by` varchar(255) DEFAULT NULL,
  `prr_no` varchar(255) DEFAULT NULL,
  `major_repair` tinyint(1) NOT NULL DEFAULT 0,
  `date_responded` datetime DEFAULT NULL,
  `date_completed` datetime DEFAULT NULL,
  `work_completed_at` timestamp NULL DEFAULT NULL,
  `resolution_confirmed_at` timestamp NULL DEFAULT NULL,
  `closed_at` timestamp NULL DEFAULT NULL,
  `archived_at` timestamp NULL DEFAULT NULL,
  `archived_by` bigint(20) unsigned DEFAULT NULL,
  `archive_reason` text DEFAULT NULL,
  `reopened_at` timestamp NULL DEFAULT NULL,
  `escalated_at` timestamp NULL DEFAULT NULL,
  `escalation_reason` text DEFAULT NULL,
  `mis_director_signature` varchar(255) DEFAULT NULL,
  `comments` text DEFAULT NULL,
  `cancellation_reason` text DEFAULT NULL,
  `feedback_rating` tinyint(3) unsigned DEFAULT NULL,
  `feedback_comment` text DEFAULT NULL,
  `feedback_resolved` tinyint(1) DEFAULT NULL,
  `feedback_submitted_at` timestamp NULL DEFAULT NULL,
  `feedback_follow_up_status` varchar(255) DEFAULT NULL,
  `feedback_follow_up_notes` text DEFAULT NULL,
  `feedback_reviewed_by` bigint(20) unsigned DEFAULT NULL,
  `feedback_reviewed_at` timestamp NULL DEFAULT NULL,
  `end_user_signature` varchar(255) DEFAULT NULL,
  `end_user_date` date DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  `status` enum('submitted','pending','processing','awaiting_requester_info','awaiting_confirmation','completed','closed','reopened','escalated','cancelled','rejected') NOT NULL DEFAULT 'submitted',
  `status_before_clarification` varchar(40) DEFAULT NULL,
  `priority` enum('low','medium','high','urgent') NOT NULL DEFAULT 'medium',
  `requested_urgency` varchar(20) DEFAULT NULL,
  `category` varchar(255) DEFAULT NULL,
  `attachment` varchar(255) DEFAULT NULL,
  `requester_designation` varchar(255) DEFAULT NULL,
  `requester_office` varchar(255) DEFAULT NULL,
  `network_services` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`network_services`)),
  `ict_equipment_services` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`ict_equipment_services`)),
  `mis_software_services` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`mis_software_services`)),
  `web_admin_services` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`web_admin_services`)),
  `property_number` varchar(255) DEFAULT NULL,
  `unit_head_name` varchar(255) DEFAULT NULL,
  `unit_head_phone` varchar(255) DEFAULT NULL,
  `prr_number` varchar(255) DEFAULT NULL,
  `mis_head_signature` text DEFAULT NULL,
  `acceptance_date` datetime DEFAULT NULL,
  `assigned_technician_id` bigint(20) unsigned DEFAULT NULL,
  `checkbox_status` tinyint(1) NOT NULL DEFAULT 0,
  `assigned_by` bigint(20) unsigned DEFAULT NULL,
  `assigned_date` timestamp NULL DEFAULT NULL,
  `expected_completion_at` timestamp NULL DEFAULT NULL,
  `expected_completion_change_reason` text DEFAULT NULL,
  `sla_paused_at` timestamp NULL DEFAULT NULL,
  `sla_total_paused_seconds` bigint(20) unsigned NOT NULL DEFAULT 0,
  `scheduled_visit_at` timestamp NULL DEFAULT NULL,
  `scheduled_location` varchar(255) DEFAULT NULL,
  `schedule_response` varchar(30) DEFAULT NULL,
  `schedule_response_note` text DEFAULT NULL,
  `schedule_responded_at` timestamp NULL DEFAULT NULL,
  `technician_notes` text DEFAULT NULL,
  `client_update` text DEFAULT NULL,
  `client_update_at` timestamp NULL DEFAULT NULL,
  `client_update_by` bigint(20) unsigned DEFAULT NULL,
  `created_by` bigint(20) unsigned DEFAULT NULL,
  `is_admin_created` tinyint(1) NOT NULL DEFAULT 0,
  `office` varchar(255) DEFAULT NULL,
  `phone` varchar(255) DEFAULT NULL,
  `services` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`services`)),
  `property_no` varchar(255) DEFAULT NULL,
  `deleted_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `control_number` (`control_number`),
  KEY `service_requests_assigned_technician_id_foreign` (`assigned_technician_id`),
  KEY `service_requests_assigned_by_foreign` (`assigned_by`),
  KEY `service_requests_created_by_foreign` (`created_by`),
  KEY `user_id` (`user_id`),
  KEY `service_requests_feedback_reviewed_by_foreign` (`feedback_reviewed_by`),
  KEY `service_requests_sla_queue_index` (`status`,`expected_completion_at`),
  KEY `service_requests_feedback_queue_index` (`feedback_resolved`,`feedback_follow_up_status`),
  KEY `service_requests_client_update_by_foreign` (`client_update_by`),
  KEY `service_requests_archived_by_foreign` (`archived_by`),
  CONSTRAINT `service_requests_archived_by_foreign` FOREIGN KEY (`archived_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_requests_assigned_by_foreign` FOREIGN KEY (`assigned_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_requests_assigned_technician_id_foreign` FOREIGN KEY (`assigned_technician_id`) REFERENCES `technicians` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_requests_client_update_by_foreign` FOREIGN KEY (`client_update_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_requests_created_by_foreign` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_requests_feedback_reviewed_by_foreign` FOREIGN KEY (`feedback_reviewed_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `service_requests_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `sessions` (
  `id` varchar(255) NOT NULL,
  `user_id` bigint(20) unsigned DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text DEFAULT NULL,
  `payload` text NOT NULL,
  `last_activity` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `sessions_user_id_index` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `settings` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `key` varchar(255) NOT NULL,
  `value` longtext DEFAULT NULL,
  `type` varchar(255) NOT NULL DEFAULT 'string',
  `category` varchar(255) NOT NULL DEFAULT 'general',
  `description` text DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `settings_key_unique` (`key`),
  KEY `settings_category_index` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `technicians` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned DEFAULT NULL,
  `email` varchar(255) DEFAULT NULL,
  `first_name` varchar(255) DEFAULT NULL,
  `last_name` varchar(255) DEFAULT NULL,
  `specialization` varchar(255) DEFAULT NULL,
  `job_assignment` varchar(100) DEFAULT NULL,
  `status` enum('available','busy','on_leave') NOT NULL DEFAULT 'available',
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `deactivated_at` timestamp NULL DEFAULT NULL,
  `deactivated_by` bigint(20) unsigned DEFAULT NULL,
  `current_workload` int(11) NOT NULL DEFAULT 0,
  `skills` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`skills`)),
  `phone` varchar(255) DEFAULT NULL,
  `notes` text DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `technicians_user_id_index` (`user_id`),
  KEY `technicians_status_index` (`status`),
  KEY `technicians_specialization_index` (`specialization`),
  KEY `technicians_deactivated_by_foreign` (`deactivated_by`),
  KEY `technicians_is_active_index` (`is_active`),
  CONSTRAINT `technicians_deactivated_by_foreign` FOREIGN KEY (`deactivated_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `technicians_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `trusted_admin_devices` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `token_hash` varchar(64) NOT NULL,
  `device_name` varchar(255) DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text DEFAULT NULL,
  `trusted_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `last_used_at` timestamp NULL DEFAULT NULL,
  `revoked_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `trusted_admin_devices_token_hash_unique` (`token_hash`),
  KEY `trusted_admin_devices_user_id_revoked_at_index` (`user_id`,`revoked_at`),
  CONSTRAINT `trusted_admin_devices_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `user_sessions` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) unsigned NOT NULL,
  `session_id` varchar(120) NOT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text DEFAULT NULL,
  `device_name` varchar(255) DEFAULT NULL,
  `last_activity_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `revoked_at` timestamp NULL DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_sessions_session_id_unique` (`session_id`),
  KEY `user_sessions_active_index` (`user_id`,`revoked_at`,`last_activity_at`),
  CONSTRAINT `user_sessions_user_id_foreign` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `full_name` varchar(255) DEFAULT NULL,
  `first_name` varchar(255) NOT NULL,
  `middle_initial` varchar(10) DEFAULT NULL,
  `last_name` varchar(255) NOT NULL,
  `office` varchar(255) NOT NULL,
  `designation` varchar(255) DEFAULT NULL,
  `phone_local` varchar(255) DEFAULT NULL,
  `username` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `email_verified_at` timestamp NULL DEFAULT NULL,
  `password` varchar(255) NOT NULL,
  `is_admin` tinyint(1) NOT NULL DEFAULT 0,
  `google2fa_secret` varchar(255) DEFAULT NULL,
  `two_factor_recovery_code` text DEFAULT NULL,
  `two_fa_enabled_at` timestamp NULL DEFAULT NULL,
  `password_history` text DEFAULT NULL,
  `password_expires_at` timestamp NULL DEFAULT NULL,
  `must_change_password` tinyint(1) NOT NULL DEFAULT 0,
  `notify_email_enabled` tinyint(1) NOT NULL DEFAULT 1,
  `notify_request_reminders` tinyint(1) NOT NULL DEFAULT 1,
  `notify_system_announcements` tinyint(1) NOT NULL DEFAULT 1,
  `notify_request_updates` tinyint(1) NOT NULL DEFAULT 1,
  `notify_security_alerts` tinyint(1) NOT NULL DEFAULT 1,
  `theme` varchar(255) NOT NULL DEFAULT 'light',
  `language` varchar(255) NOT NULL DEFAULT 'en',
  `email_verified` tinyint(1) NOT NULL DEFAULT 0,
  `failed_login_attempts` int(11) NOT NULL DEFAULT 0,
  `failed_login_window_started_at` timestamp NULL DEFAULT NULL,
  `locked_until` timestamp NULL DEFAULT NULL,
  `last_activity` timestamp NULL DEFAULT NULL,
  `session_ip` varchar(255) DEFAULT NULL,
  `session_user_agent` varchar(255) DEFAULT NULL,
  `role` enum('user','admin') NOT NULL DEFAULT 'user',
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `deactivated_at` timestamp NULL DEFAULT NULL,
  `deactivated_by` bigint(20) unsigned DEFAULT NULL,
  `remember_token` varchar(100) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `users_username_unique` (`username`),
  UNIQUE KEY `users_email_unique` (`email`),
  KEY `users_deactivated_by_foreign` (`deactivated_by`),
  KEY `users_is_active_index` (`is_active`),
  CONSTRAINT `users_deactivated_by_foreign` FOREIGN KEY (`deactivated_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
```
