#include "modules/gui/skins2/src/fsc_interaction.hpp"
#include <cassert>

int main()
{
    FscInteraction state;
    assert(!state.busy());
    state.enter();
    assert(state.busy()); // A queued video-motion notification must not arm fade.
    state.button(true);
    state.leave();
    assert(state.busy()); // A seek drag remains active outside the window.
    state.button(false);
    assert(!state.busy()); // Fade may resume after releasing outside.
    state.enter();
    state.button(true);
    state.button(false);
    assert(state.busy()); // Releasing over the toolbar must not hide it.
    state.leave();
    assert(!state.busy());
    state.enter();
    state.button(true);
    state.reset();
    assert(!state.busy()); // Leaving fullscreen cancels stale interaction state.
}
