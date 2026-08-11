import { Module } from '@nestjs/common';
import { AppController } from './app.controller';
import { AppService } from './app.service';
import { PrismaService } from './prisma.service';
import { MqttService } from './mqtt.service';
import { ReadingsController } from './readings.controller';

@Module({
  imports: [],
  controllers: [AppController, ReadingsController],
  providers: [AppService, PrismaService, MqttService],
})
export class AppModule {}