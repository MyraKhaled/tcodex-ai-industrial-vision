import { Injectable, OnModuleInit, Logger } from '@nestjs/common';
import * as mqtt from 'mqtt';
import { PrismaService } from './prisma.service';

const BROKER_URL = 'mqtt://broker.hivemq.com:1883';
const TOPIC = 'tcodex/amirakhaled/vision_system/status';

interface VisionStatusPayload {
  machine_id?: string;
  light_color: string | null;
  light_score: number;
  gauge_value: number | null;
  gauge_score: number;
  fused_score: number;
  status: string;
  last_updated: string | null;
}

@Injectable()
export class MqttService implements OnModuleInit {
  private readonly logger = new Logger(MqttService.name);
  private lastSavedKey: string | null = null;

  constructor(private prisma: PrismaService) {}

  onModuleInit() {
    const client = mqtt.connect(BROKER_URL);

    client.on('connect', () => {
      this.logger.log(`Connected to ${BROKER_URL}, subscribing to '${TOPIC}'`);
      client.subscribe(TOPIC);
    });

    client.on('message', async (topic, message) => {
      try {
        const payload: VisionStatusPayload = JSON.parse(message.toString());
        const machineId = payload.machine_id || 'machine-01';

        // Only persist a new row when the reading actually changed - avoids
        // flooding the history with one identical row per second while the
        // scene stays the same. Keyed per machine, so two machines with the
        // same reading don't get deduplicated against each other.
        const roundedGauge =
          payload.gauge_value !== null ? Math.round(payload.gauge_value) : null;
        const key = `${machineId}|${payload.light_color}|${roundedGauge}|${payload.status}`;

        if (key === this.lastSavedKey) {
          return;
        }
        this.lastSavedKey = key;

        await this.prisma.visionReading.create({
          data: {
            machineId,
            lightColor: payload.light_color,
            lightScore: payload.light_score,
            gaugeValue: payload.gauge_value,
            gaugeScore: payload.gauge_score,
            fusedScore: payload.fused_score,
            status: payload.status,
          },
        });

        this.logger.log(
          `Saved reading for ${machineId}: ${payload.status} (score=${payload.fused_score})`,
        );
      } catch (err) {
        this.logger.error('Failed to process MQTT message', err);
      }
    });

    client.on('error', (err) => {
      this.logger.error('MQTT connection error', err);
    });
  }
}