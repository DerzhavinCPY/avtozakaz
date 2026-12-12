-- Структура базы данных «АвтоЗаказ»

CREATE TABLE "accounts_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "username" text NOT NULL UNIQUE, "full_name" text NOT NULL, "phone" varchar(15) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);

CREATE TABLE "accounts_user_groups" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" bigint NOT NULL REFERENCES "accounts_user" ("id") DEFERRABLE INITIALLY DEFERRED, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "accounts_user_user_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" bigint NOT NULL REFERENCES "accounts_user" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "auth_group" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(150) NOT NULL UNIQUE);

CREATE TABLE "auth_group_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "auth_permission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "content_type_id" integer NOT NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "codename" varchar(100) NOT NULL, "name" varchar(255) NOT NULL);

CREATE TABLE "django_content_type" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app_label" varchar(100) NOT NULL, "model" varchar(100) NOT NULL);

CREATE TABLE "django_migrations" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app" varchar(255) NOT NULL, "name" varchar(255) NOT NULL, "applied" datetime NOT NULL);

CREATE TABLE "django_session" ("session_key" varchar(40) NOT NULL PRIMARY KEY, "session_data" text NOT NULL, "expire_date" datetime NOT NULL);

CREATE TABLE "fleet_car" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(160) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "vehicle_class" varchar(8) NOT NULL, "body_type" varchar(9) NOT NULL, "photo_path" varchar(255) NOT NULL, "photo_author" varchar(255) NOT NULL, "photo_source_url" varchar(200) NOT NULL, "photo_license" varchar(100) NOT NULL, "photo_license_url" varchar(200) NOT NULL, "supports_pickup" bool NOT NULL, "supports_delivery" bool NOT NULL, CONSTRAINT "fleet_valid_vehicle_class" CHECK ("vehicle_class" IN ('economy', 'comfort', 'business')), CONSTRAINT "fleet_valid_body_type" CHECK ("body_type" IN ('sedan', 'hatchback', 'crossover', 'minivan')));

CREATE TABLE "orders_booking" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "rental_start" datetime NOT NULL, "delivery_method" varchar(8) NOT NULL, "delivery_address" text NOT NULL, "delivery_fee" decimal NOT NULL, "payment_method" varchar(4) NOT NULL, "status" varchar(9) NOT NULL, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "car_id" bigint NOT NULL REFERENCES "fleet_car" ("id") DEFERRABLE INITIALLY DEFERRED, "customer_id" bigint NOT NULL REFERENCES "accounts_user" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "orders_valid_delivery_method" CHECK ("delivery_method" IN ('pickup', 'delivery')), CONSTRAINT "orders_valid_payment_method" CHECK ("payment_method" IN ('cash', 'card')), CONSTRAINT "orders_valid_status" CHECK ("status" IN ('new', 'confirmed', 'rejected')), CONSTRAINT "orders_nonnegative_delivery_fee" CHECK ("delivery_fee" >= '0'));

CREATE INDEX "accounts_user_groups_group_id_bd11a704" ON "accounts_user_groups" ("group_id");

CREATE INDEX "accounts_user_groups_user_id_52b62117" ON "accounts_user_groups" ("user_id");

CREATE UNIQUE INDEX "accounts_user_groups_user_id_group_id_59c0b32f_uniq" ON "accounts_user_groups" ("user_id", "group_id");

CREATE INDEX "accounts_user_user_permissions_permission_id_113bb443" ON "accounts_user_user_permissions" ("permission_id");

CREATE INDEX "accounts_user_user_permissions_user_id_e4f0a161" ON "accounts_user_user_permissions" ("user_id");

CREATE UNIQUE INDEX "accounts_user_user_permissions_user_id_permission_id_2ab516c2_uniq" ON "accounts_user_user_permissions" ("user_id", "permission_id");

CREATE UNIQUE INDEX "accounts_username_ci_unique" ON "accounts_user" ((LOWER("username")));

CREATE INDEX "auth_group_permissions_group_id_b120cbf9" ON "auth_group_permissions" ("group_id");

CREATE UNIQUE INDEX "auth_group_permissions_group_id_permission_id_0cd325b0_uniq" ON "auth_group_permissions" ("group_id", "permission_id");

CREATE INDEX "auth_group_permissions_permission_id_84c5c92e" ON "auth_group_permissions" ("permission_id");

CREATE INDEX "auth_permission_content_type_id_2f476e4b" ON "auth_permission" ("content_type_id");

CREATE UNIQUE INDEX "auth_permission_content_type_id_codename_01ab375a_uniq" ON "auth_permission" ("content_type_id", "codename");

CREATE UNIQUE INDEX "django_content_type_app_label_model_76bd3d3b_uniq" ON "django_content_type" ("app_label", "model");

CREATE INDEX "django_session_expire_date_a5c62663" ON "django_session" ("expire_date");

CREATE INDEX "orders_booking_car_id_7c9fade2" ON "orders_booking" ("car_id");

CREATE INDEX "orders_booking_customer_id_34e64a17" ON "orders_booking" ("customer_id");
