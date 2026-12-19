// Prisma client shared by every module (apps/api/src/platform/database in Dilee ERP).
import { PrismaClient } from "@prisma/client";

export const db = new PrismaClient();
