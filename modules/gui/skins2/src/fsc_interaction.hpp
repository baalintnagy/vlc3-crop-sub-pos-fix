#ifndef VLC_SKINS2_FSC_INTERACTION_HPP
#define VLC_SKINS2_FSC_INTERACTION_HPP

// Video motion notifications can arrive after the pointer enters the toolbar.
// Never let those notifications restart auto-hide during a click or seek drag.
class FscInteraction
{
public:
    FscInteraction() : inside(false), pressed(false) {}
    void enter() { inside = true; }
    void leave() { inside = false; }
    void button(bool down) { pressed = down; }
    void reset() { inside = pressed = false; }
    bool busy() const { return inside || pressed; }
private:
    bool inside;
    bool pressed;
};
#endif
