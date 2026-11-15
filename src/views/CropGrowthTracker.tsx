import React, { useState } from 'react';
import { useFarm } from '../context/FarmContext';
import {
  Camera,
  Upload,
  Calendar,
  Layers,
  Sprout,
  PlusCircle,
  TrendingUp,
  Trash2,
  Droplet,
  Info,
  Clock,
  Sparkles
} from 'lucide-react';
import { CropGrowthEntry } from '../types';

export const CropGrowthTracker: React.FC = () => {
  const {
    fields,
    selectedFieldId,
    growthEntries,
    addGrowthEntry,
    deleteGrowthEntry,
    validatedReading,
    t
  } = useFarm();

  const [showModal, setShowModal] = useState(false);
  const [photoPreview, setPhotoPreview] = useState<string | null>(null);
  const [fieldId, setFieldId] = useState(selectedFieldId);
  const [stage, setStage] = useState<CropGrowthEntry['growthStage']>('Vegetative');
  const [heightCm, setHeightCm] = useState<number>(25);
  const [healthStatus, setHealthStatus] = useState<CropGrowthEntry['healthStatus']>('Good');
  const [notes, setNotes] = useState('');

  // Handle camera photo or file upload
  const handlePhotoUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPhotoPreview(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSaveEntry = (e: React.FormEvent) => {
    e.preventDefault();
    if (!photoPreview) {
      alert("Please upload or take a crop photo first!");
      return;
    }

    const field = fields.find(f => f.id === fieldId);
    addGrowthEntry({
      fieldId,
      cropType: field?.cropType || 'Crop',
      growthStage: stage,
      photoUrl: photoPreview,
      plantHeightCm: Number(heightCm),
      healthStatus,
      notes: notes || 'Growth observation recorded.',
      soilMoistureAtCapture: validatedReading.soilMoisture ?? undefined
    });

    setShowModal(false);
    setPhotoPreview(null);
    setNotes('');
  };

  const filteredEntries = growthEntries.filter(g => g.fieldId === selectedFieldId);

  return (
    <div className="space-y-6">
      {/* Title & Action Banner */}
      <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-black text-slate-900 tracking-tight flex items-center space-x-2">
            <Sprout className="w-6 h-6 text-emerald-600" />
            <span>Crop Growth & Photo Progress Tracker</span>
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-1">
            Capture photos of your crops across development stages, record plant height, and track foliage health.
          </p>
        </div>

        <button
          onClick={() => {
            setFieldId(selectedFieldId);
            setShowModal(true);
          }}
          className="flex items-center space-x-2 px-4 py-2.5 bg-emerald-800 hover:bg-emerald-900 text-white rounded-xl font-bold text-xs shadow-sm transition self-start md:self-auto cursor-pointer"
        >
          <Camera className="w-4 h-4 text-emerald-300" />
          <span>Upload Crop Photo</span>
        </button>
      </div>

      {/* Summary KPI Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-2xl p-4 border border-slate-200 shadow-xs">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Total Observations</span>
          <p className="text-2xl font-black text-slate-900 mt-1">{filteredEntries.length} Photos Logged</p>
          <span className="text-[11px] text-slate-500">For {fields.find(f => f.id === selectedFieldId)?.name}</span>
        </div>

        <div className="bg-white rounded-2xl p-4 border border-slate-200 shadow-xs">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Latest Growth Stage</span>
          <p className="text-2xl font-black text-emerald-700 mt-1">
            {filteredEntries[0]?.growthStage || fields.find(f => f.id === selectedFieldId)?.cropStage || 'Vegetative'}
          </p>
          <span className="text-[11px] text-slate-500">{fields.find(f => f.id === selectedFieldId)?.cropType}</span>
        </div>

        <div className="bg-white rounded-2xl p-4 border border-slate-200 shadow-xs">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Current Soil Water</span>
          <p className="text-2xl font-black text-slate-800 mt-1">
            {validatedReading.soilMoisture !== null ? `${validatedReading.soilMoisture}%` : '--'}
          </p>
          <span className="text-[11px] text-emerald-700 font-semibold">Live ESP32 telemetry</span>
        </div>
      </div>

      {/* Gallery & Timeline */}
      {filteredEntries.length === 0 ? (
        <div className="bg-white rounded-2xl p-12 text-center border border-slate-200 shadow-sm max-w-xl mx-auto space-y-3">
          <div className="w-16 h-16 rounded-full bg-emerald-50 text-emerald-600 flex items-center justify-center mx-auto">
            <Camera className="w-8 h-8" />
          </div>
          <h3 className="font-bold text-slate-800 text-base">No Photos Logged for this Plot Yet</h3>
          <p className="text-xs text-slate-500 leading-relaxed">
            Take a picture of your seedling, leaves, or fruit setting to begin tracking your crop's visual journey and health progression.
          </p>
          <button
            onClick={() => {
              setFieldId(selectedFieldId);
              setShowModal(true);
            }}
            className="px-5 py-2.5 bg-emerald-800 hover:bg-emerald-900 text-white rounded-xl font-bold text-xs shadow transition cursor-pointer"
          >
            Take First Crop Photo
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredEntries.map(entry => (
            <div key={entry.id} className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm flex flex-col hover:border-slate-300 transition">
              <div className="relative h-56 bg-slate-100 overflow-hidden group">
                <img
                  src={entry.photoUrl}
                  alt={entry.growthStage}
                  className="w-full h-full object-cover group-hover:scale-105 transition duration-500"
                />
                <span className="absolute top-3 left-3 px-2.5 py-1 bg-emerald-950/85 backdrop-blur-md text-white text-xs font-bold rounded-lg shadow-sm">
                  {entry.growthStage}
                </span>
                <span className="absolute top-3 right-3 px-2.5 py-1 bg-black/65 backdrop-blur-md text-white text-[11px] font-semibold rounded-lg shadow-sm">
                  {new Date(entry.timestamp).toLocaleDateString()}
                </span>
              </div>

              <div className="p-4 space-y-3 flex-1 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-900">{entry.cropType}</span>
                    <span className={`px-2.5 py-0.5 rounded-full font-bold text-[10px] ${
                      entry.healthStatus === 'Excellent' ? 'bg-emerald-100 text-emerald-800 border border-emerald-300' :
                      entry.healthStatus === 'Water Stressed' ? 'bg-amber-100 text-amber-800 border border-amber-300' :
                      entry.healthStatus === 'Needs Attention' ? 'bg-rose-100 text-rose-800 border border-rose-300' :
                      'bg-blue-100 text-blue-800 border border-blue-300'
                    }`}>
                      {entry.healthStatus}
                    </span>
                  </div>

                  <p className="text-xs text-slate-600 mt-2 bg-slate-50 p-2.5 rounded-xl border border-slate-100 italic">
                    "{entry.notes}"
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
                  <div className="flex items-center space-x-3">
                    {entry.plantHeightCm && <span>Height: <strong>{entry.plantHeightCm} cm</strong></span>}
                    {entry.soilMoistureAtCapture !== undefined && (
                      <span className="flex items-center text-emerald-700 font-semibold" title="Soil moisture when photo was taken">
                        <Droplet className="w-3 h-3 mr-0.5 text-blue-500" /> {entry.soilMoistureAtCapture}% moisture
                      </span>
                    )}
                  </div>

                  <button
                    onClick={() => {
                      if (confirm("Delete this crop photo log?")) deleteGrowthEntry(entry.id);
                    }}
                    className="text-slate-400 hover:text-rose-600 p-1 rounded transition"
                    title="Delete log"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Upload Crop Photo Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 shadow-2xl space-y-4 max-h-[90vh] overflow-y-auto">
            <h2 className="text-lg font-bold text-slate-900">Record Crop Visual Inspection</h2>

            <form onSubmit={handleSaveEntry} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Crop Picture (Camera or File)</label>
                <div className="border-2 border-dashed border-slate-300 rounded-2xl p-4 text-center hover:border-emerald-500 transition">
                  {photoPreview ? (
                    <div className="relative">
                      <img src={photoPreview} alt="Preview" className="h-44 mx-auto rounded-xl object-cover shadow" />
                      <button
                        type="button"
                        onClick={() => setPhotoPreview(null)}
                        className="mt-2 text-rose-600 font-bold hover:underline block mx-auto cursor-pointer"
                      >
                        Retake / Choose Different Photo
                      </button>
                    </div>
                  ) : (
                    <label className="cursor-pointer flex flex-col items-center space-y-2 py-4">
                      <Upload className="w-8 h-8 text-slate-400" />
                      <span className="font-bold text-slate-700">Click to upload or take a photo</span>
                      <span className="text-[11px] text-slate-400">Supports Camera capture on mobile / desktop image files</span>
                      <input
                        type="file"
                        accept="image/*"
                        capture="environment"
                        onChange={handlePhotoUpload}
                        className="hidden"
                      />
                    </label>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Field Zone</label>
                  <select
                    value={fieldId}
                    onChange={(e) => setFieldId(e.target.value)}
                    className="w-full p-2.5 rounded-xl border border-slate-200 font-semibold"
                  >
                    {fields.map(f => (
                      <option key={f.id} value={f.id}>{f.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Growth Stage</label>
                  <select
                    value={stage}
                    onChange={(e) => setStage(e.target.value as any)}
                    className="w-full p-2.5 rounded-xl border border-slate-200 font-semibold"
                  >
                    <option value="Seedling">Seedling</option>
                    <option value="Vegetative">Vegetative</option>
                    <option value="Flowering">Flowering</option>
                    <option value="Fruit Setting">Fruit Setting</option>
                    <option value="Maturity / Harvesting">Maturity / Harvesting</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Plant Height (cm)</label>
                  <input
                    type="number"
                    value={heightCm}
                    onChange={(e) => setHeightCm(Number(e.target.value))}
                    className="w-full p-2.5 rounded-xl border border-slate-200 font-semibold"
                    placeholder="e.g. 25"
                  />
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Observed Health</label>
                  <select
                    value={healthStatus}
                    onChange={(e) => setHealthStatus(e.target.value as any)}
                    className="w-full p-2.5 rounded-xl border border-slate-200 font-semibold"
                  >
                    <option value="Excellent">Excellent</option>
                    <option value="Good">Good</option>
                    <option value="Needs Attention">Needs Attention</option>
                    <option value="Water Stressed">Water Stressed</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Field Notes</label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="e.g., Healthy leaf canopy, roots looking firm, no yellowing."
                  rows={2}
                  className="w-full p-2.5 rounded-xl border border-slate-200 font-medium"
                />
              </div>

              <div className="flex justify-end space-x-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 border border-slate-200 rounded-xl font-bold text-slate-600 hover:bg-slate-50 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-emerald-800 hover:bg-emerald-900 text-white rounded-xl font-bold shadow-sm cursor-pointer"
                >
                  Save Photo Log
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
