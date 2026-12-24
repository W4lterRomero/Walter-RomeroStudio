import {Config} from '@remotion/cli/config';

Config.setEntryPoint('./src/index.tsx');
Config.setVideoImageFormat('jpeg');
Config.setConcurrency(4); // i5-1145G7: 4 nucleos fisicos
// 'if-possible' fallaba (write EOF) en esta PC; se renderiza por CPU
Config.setHardwareAcceleration('disable');
