import { Controller, Get, Query } from '@nestjs/common';
import { PrismaService } from './prisma.service';

@Controller('readings')
export class ReadingsController {
  constructor(private prisma: PrismaService) {}

  @Get()
  async getReadings(@Query('limit') limit?: string) {
    const take = limit ? parseInt(limit, 10) : 50;
    return this.prisma.visionReading.findMany({
      orderBy: { createdAt: 'desc' },
      take,
    });
  }

  @Get('latest')
  async getLatest() {
    return this.prisma.visionReading.findFirst({
      orderBy: { createdAt: 'desc' },
    });
  }
}