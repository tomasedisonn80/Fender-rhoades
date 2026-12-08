#include "rhodes/mark_i_favorites.hpp"
#include "rhodes/mark_i_user_sound.hpp"

#include <iostream>
#include <iterator>

namespace {

bool check_favorites(const std::filesystem::path& root) {
    using namespace rhodes::mark_i_ui;
    const auto file = root / "config" / "favorites-v1";
    Favorites selection;
    selection.set(7);
    selection.set(15);
    if (!load_favorites(file).none() ||
        !save_favorites(file, selection) || load_favorites(file) != selection) { return false; }
    selection.reset(7);
    if (!save_favorites(file, selection) || load_favorites(file) != selection) { return false; }
    if (save_favorites({}, selection) || save_favorites(root / "config", selection)) { return false; }
    const auto permissions = std::filesystem::status(file).permissions();
    if ((permissions & std::filesystem::perms::group_all) != std::filesystem::perms::none ||
        (permissions & std::filesystem::perms::others_all) != std::filesystem::perms::none) {
        return false;
    }
    std::ofstream(file) << "01\n";
    if (load_favorites(file).count() != 1 || !load_favorites(file)[1]) { return false; }
    std::ofstream(file) << "01\ntrailing";
    if (!load_favorites(file).none()) { return false; }
    std::ofstream(file) << "invalid\n";
    return load_favorites(file).none() &&
        std::distance(std::filesystem::directory_iterator(file.parent_path()),
                      std::filesystem::directory_iterator{}) == 1;
}

bool check_user_sound(const std::filesystem::path& root) {
    using namespace rhodes;
    using namespace rhodes::mark_i_ui;
    const auto file = root / "config" / "user-sound-v1";
    UserSound sound{7, kMarkIPresets[7].params};
    sound.params.set_normalized(MarkIParamId::Volume, 0.12345678901234567);
    sound.params.set_normalized(MarkIParamId::VelocityCurve, 0.76543210987654321);
    if (load_user_sound(file) || !save_user_sound(file, sound)) { return false; }
    const auto restored = load_user_sound(file);
    if (!restored || restored->factory_base != 7 || encode_user_sound(*restored) != encode_user_sound(sound)) {
        return false;
    }
    const auto valid = encode_user_sound(sound);
    if (decode_user_sound(valid + "extra\n") || decode_user_sound(valid.substr(0, valid.size() - 1))) {
        return false;
    }
    auto malformed = valid;
    const auto base = user_sound_version.size();
    malformed.replace(base, 1, "99");
    if (decode_user_sound(malformed)) { return false; }
    malformed = valid;
    const auto volume = malformed.find('\n', base) + 1;
    malformed.replace(volume, malformed.find('\n', volume) - volume, "nan");
    if (decode_user_sound(malformed)) { return false; }
    malformed = valid;
    auto cabinet = volume;
    for (int i = 0; i < 10; ++i) { cabinet = malformed.find('\n', cabinet) + 1; }
    malformed.replace(cabinet, malformed.find('\n', cabinet) - cabinet, "0.2");
    if (decode_user_sound(malformed)) { return false; }
    std::ofstream(file) << std::string(4096, '1');
    if (load_user_sound(file)) { return false; }
    return save_user_sound(file, sound) && load_user_sound(file).has_value();
}

} // namespace

int main() {
    auto pattern = (std::filesystem::temp_directory_path() / "fender-favorites-XXXXXX").string();
    if (!mkdtemp(pattern.data())) { return 1; }
    const bool result = check_favorites(pattern) && check_user_sound(pattern);
    std::filesystem::remove_all(pattern);
    if (!result) {
        std::cerr << "User configuration did not preserve preset data or reject malformed files\n";
        return 1;
    }
}
