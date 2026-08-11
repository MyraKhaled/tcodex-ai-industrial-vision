import { Injectable, OnModuleInit, OnModuleDestroy, Logger } from '@nestjs/common';
import { PrismaClient } from '@prisma/client';

@Injectable()
export class PrismaService
  extends PrismaClient
  implements OnModuleInit, OnModuleDestroy
{
  private readonly logger = new Logger(PrismaService.name);

  async onModuleInit() {
    try {
      await this.$connect();
      this.logger.log('Connected to MongoDB');
    } catch (err) {
      // Do not crash the whole server on a temporary network hiccup
      // (e.g. wifi drop while resolving the MongoDB Atlas hostname).
      // The app keeps running; Prisma will retry lazily on the next query.
      this.logger.error(
        'Could not connect to MongoDB on startup (will retry on next query). ' +
        'Check your internet connection.',
        err,
      );
    }
  }

  async onModuleDestroy() {
    await this.$disconnect();
  }
}