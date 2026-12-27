/* SPDX-License-Identifier: GPL-2.0 */
/* Print the master table positions of the kernel header, for test.py. */
#include "kstub.h"
#include "atom.h"
int main(void)
{
#define C(n, m) printf("C " #n " %zu\n", offsetof(ATOM_MASTER_LIST_OF_COMMAND_TABLES, m) / 2)
#define D(n) printf("D " #n " %zu\n", offsetof(ATOM_MASTER_LIST_OF_DATA_TABLES, n) / 2)
	C(ASIC_Init, ASIC_Init); C(EnableCRTCMemReq, EnableCRTCMemReq); C(SetPixelClock, SetPixelClock);
	C(DAC_LoadDetection, DAC_LoadDetection); C(TMDS2EncoderControl, LVTMAEncoderControl);
	C(DAC1EncoderControl, DAC1EncoderControl); C(DAC2EncoderControl, DAC2EncoderControl);
	C(TMDS1EncoderControl, TMDSAEncoderControl); C(EnableScaler, EnableScaler); C(BlankCRTC, BlankCRTC);
	C(EnableCRTC, EnableCRTC); C(SetCRTC_Timing, SetCRTC_Timing); C(SetCRTC_OverScan, SetCRTC_OverScan);
	C(SelectCRTC_Source, SelectCRTC_Source); C(GetMemoryClock, GetMemoryClock); C(GetEngineClock, GetEngineClock);
	C(UpdateCRTC_DoubleBufferRegisters, UpdateCRTC_DoubleBufferRegisters);
	C(SetCRTC_UsingDTDTiming, SetCRTC_UsingDTDTiming); C(LVTMAOutputControl, LVTMAOutputControl);
	C(EnableSpreadSpectrumOnPPLL, EnableSpreadSpectrumOnPPLL); C(TMDSAOutputControl, TMDSAOutputControl);
	C(DAC1OutputControl, DAC1OutputControl); C(DAC2OutputControl, DAC2OutputControl);
	C(SetEngineClock, SetEngineClock); C(SetMemoryClock, SetMemoryClock); C(SetVoltage, SetVoltage);
	C(DynamicClockGating, DynamicClockGating); C(SpeedFanControl, SpeedFanControl);
	C(ComputeMemoryEnginePLL, ComputeMemoryEnginePLL); C(DynamicMemorySettings, DynamicMemorySettings);
	D(FirmwareInfo); D(SupportedDevicesInfo); D(GPIO_I2C_Info); D(IndirectIOAccess);
	printf("C COUNT %zu\nD COUNT %zu\n", sizeof(ATOM_MASTER_LIST_OF_COMMAND_TABLES) / 2,
	       sizeof(ATOM_MASTER_LIST_OF_DATA_TABLES) / 2);
	printf("S FirmwareInfo %zu\nS GPIO_I2C_Info %zu\nS SupportedDevicesInfo %zu\n", sizeof(ATOM_FIRMWARE_INFO),
	       sizeof(ATOM_COMMON_TABLE_HEADER) + 2 * sizeof(ATOM_GPIO_I2C_ASSIGMENT), sizeof(ATOM_SUPPORTED_DEVICES_INFO_2d1));
	return 0;
}
