// PORT BY ONYX$OUL-1 — one local Ballistica input device per paired phone/standard gamepad.
// Included inside namespace ballistica::base in the SDL web adapter. One browser-thread producer,
// one engine-main-thread consumer. Only fixed-size controller samples are accepted, never game commands.
struct OnyxPadEvent { int slot, connected, x, y, keys; };
static OnyxPadEvent g_onyx_events[512];
static std::atomic<unsigned> g_onyx_read{0}, g_onyx_write{0};
extern "C" EMSCRIPTEN_KEEPALIVE int onyx_pad(int slot, int connected, int x, int y, int keys) {
  if (slot < 0 || slot >= 8) return 0;
  auto w = g_onyx_write.load(std::memory_order_relaxed);
  if (w - g_onyx_read.load(std::memory_order_acquire) >= 512u) return 0;
  g_onyx_events[w & 511u] = {slot, connected != 0, std::clamp(x, -32767, 32767),
                              std::clamp(y, -32767, 32767), keys & 63};
  g_onyx_write.store(w + 1, std::memory_order_release); return 1;
}
static void OnyxPumpPads() {
  struct Device { JoystickInput* ptr{}; int x{}, y{}, keys{}; };
  static Device slots[8];
  if (!g_base->logic || !g_base->logic->event_loop()) return;
  auto r = g_onyx_read.load(std::memory_order_relaxed);
  const auto w = g_onyx_write.load(std::memory_order_acquire);
  while (r != w) {
    auto e = g_onyx_events[(r++) & 511u]; auto& s = slots[e.slot];
    if (!e.connected) {
      if (s.ptr) g_base->input->PushRemoveInputDeviceCall(s.ptr, false);
      s = {}; continue;
    }
    if (!s.ptr) {
      s.ptr = Object::NewDeferred<JoystickInput>(-1, std::string("Party Pad ") + std::to_string(e.slot+1), false, false);
      g_base->input->PushAddInputDeviceCall(s.ptr, true);
    }
    auto axis=[&](int a,int v) { BAEvent out{}; out.type=BA_JOYAXISMOTION; out.jaxis.axis=a;
      out.jaxis.value=static_cast<int16_t>(v); g_base->input->PushJoystickEvent(out,s.ptr); };
    if (e.x!=s.x) axis(0,e.x); if (e.y!=s.y) axis(1,e.y);
    s.x=e.x; s.y=e.y;
    for (int i=0;i<6;i++) if ((s.keys ^ e.keys) & (1<<i)) {
      const bool down=(e.keys & (1<<i))!=0; BAEvent out{};
      out.type=down?BA_JOYBUTTONDOWN:BA_JOYBUTTONUP; out.jbutton.button=i; out.jbutton.state=down?1:0;
      g_base->input->PushJoystickEvent(out,s.ptr);
    }
    s.keys=e.keys;
  }
  g_onyx_read.store(r,std::memory_order_release);
}
