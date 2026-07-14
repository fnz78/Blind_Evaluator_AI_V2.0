import React, { useState } from 'react';
import { Volume2, HelpCircle, Sliders } from 'lucide-react';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';
import { useSession } from '../contexts/SessionContext';

export const Settings: React.FC = () => {
  const { triggerAnnouncement } = useSession();
  
  const [speechSpeed, setSpeechSpeed] = useState<number>(() => {
    const val = localStorage.getItem('speech_speed');
    return val ? parseFloat(val) : 1.25;
  });
  
  const [speechVolume, setSpeechVolume] = useState<number>(() => {
    const val = localStorage.getItem('speech_volume');
    return val ? parseFloat(val) : 1.0;
  });

  const [screenReaderAnnouncements, setScreenReaderAnnouncements] = useState<boolean>(() => {
    const val = localStorage.getItem('speech_announcements');
    return val !== 'false';
  });

  const [micDeviceIndex, setMicDeviceIndex] = useState<number>(1);

  const saveSettings = () => {
    localStorage.setItem('speech_speed', speechSpeed.toString());
    localStorage.setItem('speech_volume', speechVolume.toString());
    localStorage.setItem('speech_announcements', screenReaderAnnouncements.toString());
    triggerAnnouncement(`Configuration saved successfully. Voice speed set to ${speechSpeed}x. Volume set to ${Math.round(speechVolume * 100)} percent. Screen reader status ${screenReaderAnnouncements ? 'active' : 'disabled'}.`);
  };

  return (
    <div className="space-y-8 font-sans p-2">
      {/* Header */}
      <div className="flex justify-between items-end border-b border-zinc-900 pb-5">
        <div className="space-y-1.5">
          <h1 className="text-3xl font-extrabold text-white tracking-tight uppercase">Settings & A11y</h1>
          <p className="text-zinc-500 font-light text-sm">Configure voice feedbacks, speed parameters, and shortcut bounds.</p>
        </div>
        <Button onClick={saveSettings} variant="primary">
          Save Settings
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

        {/* Left Columns: Parameters */}
        <div className="lg:col-span-2 space-y-6">

          {/* Voice speed selector */}
          <Card className="p-6 bg-zinc-950 border border-zinc-800 space-y-5">
            <div className="flex items-center space-x-3 border-b border-zinc-900 pb-3">
              <Sliders className="w-5 h-5 text-white" />
              <h3 className="text-sm font-semibold text-white tracking-widest uppercase">Speech Output</h3>
            </div>

            <div className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-xs font-mono tracking-wider text-zinc-400 uppercase">
                  <span>Assistant Speech Speed</span>
                  <span>{speechSpeed}x</span>
                </div>
                <input
                  type="range"
                  min={0.5}
                  max={2.0}
                  step={0.1}
                  value={speechSpeed}
                  onChange={(e) => setSpeechSpeed(parseFloat(e.target.value))}
                  className="w-full h-1 bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-white"
                  aria-label="Speech Speed slider"
                />
              </div>

              <div className="space-y-2">
                <div className="flex justify-between text-xs font-mono tracking-wider text-zinc-400 uppercase">
                  <span>Assistant Speech Volume</span>
                  <span>{Math.round(speechVolume * 100)}%</span>
                </div>
                <input
                  type="range"
                  min={0.1}
                  max={1.0}
                  step={0.1}
                  value={speechVolume}
                  onChange={(e) => setSpeechVolume(parseFloat(e.target.value))}
                  className="w-full h-1 bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-white"
                  aria-label="Speech Volume slider"
                />
              </div>

              <div className="flex items-center justify-between pt-2">
                <div className="space-y-0.5">
                  <span className="text-sm font-semibold text-zinc-200">Live Audio Announcements</span>
                  <span className="text-xs text-zinc-500 block">Announce grading results immediately to screen-readers.</span>
                </div>
                <button
                  onClick={() => setScreenReaderAnnouncements(!screenReaderAnnouncements)}
                  className={`
                    w-12 h-6 rounded-full transition-colors relative focus-ring cursor-pointer
                    ${screenReaderAnnouncements ? 'bg-white' : 'bg-zinc-800'}
                  `}
                  aria-label="Toggle live announcements"
                >
                  <div
                    className={`w-4 h-4 rounded-full absolute top-1 transition-all ${screenReaderAnnouncements ? 'bg-black left-7' : 'bg-zinc-500 left-1'}`}
                  />
                </button>
              </div>
            </div>
          </Card>

          {/* Hardware Mic setup */}
          <Card className="p-6 bg-zinc-950 border border-zinc-800 space-y-4">
            <div className="flex items-center space-x-3 border-b border-zinc-900 pb-3">
              <Volume2 className="w-5 h-5 text-white" />
              <h3 className="text-sm font-semibold text-white tracking-widest uppercase">Audio Hardware</h3>
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-medium tracking-wider text-zinc-400 uppercase" htmlFor="mic-device">
                Input Microphone Device Index
              </label>
              <select
                id="mic-device"
                value={micDeviceIndex}
                onChange={(e) => setMicDeviceIndex(parseInt(e.target.value))}
                className="w-full bg-zinc-900 border border-zinc-800 text-sm px-4 py-3 rounded-2xl outline-none focus:border-zinc-700 text-white cursor-pointer"
              >
                <option value={0}>Primary Audio Device (Index 0)</option>
                <option value={1}>Secondary Mic (Index 1 - Default)</option>
                <option value={2}>Virtual Audio Cable (Index 2)</option>
              </select>
            </div>
          </Card>

        </div>

        {/* Right Column: Shortcut guides */}
        <Card className="p-6 bg-zinc-950 border border-zinc-800 space-y-4 lg:col-span-1">
          <div className="flex items-center space-x-3 border-b border-zinc-900 pb-3">
            <HelpCircle className="w-5 h-5 text-white" />
            <h3 className="text-sm font-semibold text-white tracking-widest uppercase">Key Shortcuts</h3>
          </div>

          <div className="space-y-3 font-mono text-xs">
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Record Mic</span>
              <kbd className="bg-zinc-900 text-white px-2 py-0.5 rounded border border-zinc-800">Space</kbd>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Next Question</span>
              <kbd className="bg-zinc-900 text-white px-2 py-0.5 rounded border border-zinc-800">&rarr;</kbd>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Previous Q</span>
              <kbd className="bg-zinc-900 text-white px-2 py-0.5 rounded border border-zinc-800">&larr;</kbd>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Check Answer</span>
              <kbd className="bg-zinc-900 text-white px-2 py-0.5 rounded border border-zinc-800">C</kbd>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-zinc-500">Assign Grade</span>
              <kbd className="bg-zinc-900 text-white px-2 py-0.5 rounded border border-zinc-800">0 - 9</kbd>
            </div>
          </div>
        </Card>

        {/* Voice Command Guide */}
        <Card className="p-6 bg-zinc-950 border border-zinc-800 space-y-4 lg:col-span-1 mt-6">
          <div className="flex items-center space-x-3 border-b border-zinc-900 pb-3">
            <HelpCircle className="w-5 h-5 text-white" />
            <h3 className="text-sm font-semibold text-white tracking-widest uppercase">Voice Commands</h3>
          </div>

          <div className="space-y-3 font-mono text-xs">
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Scan &amp; List Papers</span>
              <span className="text-white px-2 py-0.5">"Scan files"</span>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Open a Paper</span>
              <span className="text-white px-2 py-0.5">"Open file 1"</span>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Navigate Questions</span>
              <span className="text-white px-2 py-0.5">"Next" / "Previous"</span>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-900/60">
              <span className="text-zinc-500">Check Answer</span>
              <span className="text-white px-2 py-0.5">"Check answer"</span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-zinc-500">Give Marks</span>
              <span className="text-white px-2 py-0.5">"Give 3 marks"</span>
            </div>
          </div>
        </Card>

      </div>
    </div>
  );
};
export default Settings;
