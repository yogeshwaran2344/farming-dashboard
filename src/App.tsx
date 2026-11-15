import React, { useState } from 'react';
import { FarmProvider, useFarm } from './context/FarmContext';
import { Header } from './components/Header';
import { Sidebar } from './components/Sidebar';

import { DashboardOverview } from './views/DashboardOverview';
import { LiveSensors } from './views/LiveSensors';
import { IrrigationManagement } from './views/IrrigationManagement';
import { HistoryReports } from './views/HistoryReports';
import { AlertsView } from './views/AlertsView';
import { FarmManagement } from './views/FarmManagement';
import { FarmerAssistant } from './views/FarmerAssistant';
import { SettingsView } from './views/SettingsView';
import { CropGrowthTracker } from './views/CropGrowthTracker';

import { Radio, Activity, RefreshCw } from 'lucide-react';

const DashboardContent: React.FC = () => {
  const {
    activeTab,
    liveConnectionStatus,
    totalPacketsReceived,
    lastReceivedTime,
    validatedReading,
    refreshData,
    selectedField,
    pumpState,
    startPump,
    requestNotificationPermission,
  } = useFarm();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Request browser desktop notification permission
  React.useEffect(() => {
    requestNotificationPermission();
  }, [requestNotificationPermission]);

  const isDrySoil =
    validatedReading.isLiveReliable &&
    validatedReading.soilMoisture !== null &&
    selectedField &&
    validatedReading.soilMoisture < selectedField.targetMoistureMin;

  const renderActiveView = () => {
    switch (activeTab) {
      case 'overview':
        return <DashboardOverview />;
      case 'sensors':
        return <LiveSensors />;
      case 'irrigation':
        return <IrrigationManagement />;
      case 'history':
        return <HistoryReports />;
      case 'alerts':
        return <AlertsView />;
      case 'farm':
        return <FarmManagement />;
      case 'growth':
        return <CropGrowthTracker />;
      case 'assistant':
        return <FarmerAssistant />;
      case 'settings':
        return <SettingsView />;
      default:
        return <DashboardOverview />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">
      {/* Top Header */}
      <Header
        onToggleSidebar={() => setSidebarOpen(prev => !prev)}
      />

      {/* Real-Time Live Hardware Telemetry Status Ribbon */}
      <div className="bg-emerald-950 text-emerald-200 border-b border-emerald-900/60 text-xs px-4 py-2 transition-colors">
        <div className="max-w-7xl mx-auto w-full flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <span className={`w-2 h-2 rounded-full ${
              liveConnectionStatus === 'connected' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'
            }`} />
            <span className="font-extrabold text-white uppercase tracking-wider text-[11px]">
              Real-Time Hardware Telemetry Stream:
            </span>
            <span className="hidden sm:inline text-emerald-300">
              {liveConnectionStatus === 'connected'
                ? `Active ESP32 Stream • Telemetry verified • Latency: ${validatedReading.stalenessMinutes === 0 ? '<1m' : `${validatedReading.stalenessMinutes}m`}`
                : 'Listening for ESP32 broadcast packets via FastAPI / Local Bridge...'}
            </span>
          </div>

          <div className="flex items-center space-x-3 text-[11px] font-mono">
            <span className="hidden md:inline bg-emerald-900/80 px-2.5 py-0.5 rounded border border-emerald-700/60 text-emerald-300">
              Packets: {totalPacketsReceived}
            </span>
            <span className="text-emerald-400">
              {lastReceivedTime
                ? `Last: ${new Date(lastReceivedTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}`
                : 'Awaiting sync'}
            </span>
            <button
              onClick={() => refreshData()}
              className="p-1 hover:bg-emerald-800 rounded text-emerald-300 hover:text-white transition"
              title="Ping Telemetry Stream"
            >
              <RefreshCw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Main Layout Area */}
      <div className="flex-1 flex max-w-7xl w-full mx-auto">
        {/* Navigation Sidebar */}
        <Sidebar
          isOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
        />

        {/* Dynamic Page Content */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 overflow-y-auto">
          {/* Interactive Dry Soil Notification & Pump Control Banner */}
          {isDrySoil && (
            <div className="mb-6 p-4 rounded-2xl bg-amber-500/15 border-2 border-amber-500 text-amber-950 flex flex-col sm:flex-row items-center justify-between gap-4 shadow-md animate-pulse">
              <div className="flex items-center space-x-3.5">
                <div className="w-10 h-10 rounded-xl bg-amber-500 text-white flex items-center justify-center font-black text-xl flex-shrink-0 shadow-xs">
                  ⚠️
                </div>
                <div>
                  <h4 className="font-black text-sm text-amber-950 tracking-tight">
                    DRY SOIL ALERT: {selectedField.name} is at {validatedReading.soilMoisture}% (Trigger: {selectedField.targetMoistureMin}%)
                  </h4>
                  <p className="text-xs text-amber-800 mt-0.5 leading-relaxed">
                    Live telemetry reports moisture below the crop minimum threshold. Soil is drying out — manual irrigation is recommended.
                  </p>
                </div>
              </div>

              <div className="flex items-center space-x-2 flex-shrink-0">
                {pumpState.status === 'OFF' ? (
                  <button
                    onClick={startPump}
                    className="flex items-center space-x-1.5 px-4 py-2.5 bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-xs rounded-xl shadow-sm transition cursor-pointer"
                  >
                    <span>💧 Turn On Pump Now (30 Min)</span>
                  </button>
                ) : (
                  <span className="flex items-center space-x-1.5 px-3 py-2 bg-emerald-100 text-emerald-800 font-bold text-xs rounded-xl border border-emerald-300">
                    <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping" />
                    <span>✓ Irrigation Pump Running</span>
                  </span>
                )}
              </div>
            </div>
          )}

          {renderActiveView()}
        </main>
      </div>
    </div>
  );
};

export function App() {
  return (
    <FarmProvider>
      <DashboardContent />
    </FarmProvider>
  );
}

export default App;
