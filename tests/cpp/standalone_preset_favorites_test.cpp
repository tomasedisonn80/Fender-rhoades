#include "../../apps/standalone/preset_favorites.hpp"

#include <iostream>
#include <iterator>

namespace {

bool check_favorites(const std::filesystem::path& root) {
    using namespace rhodes::standalone;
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

} // namespace

int main() {
    auto pattern = (std::filesystem::temp_directory_path() / "fender-favorites-XXXXXX").string();
    if (!mkdtemp(pattern.data())) { return 1; }
    const bool result = check_favorites(pattern);
    std::filesystem::remove_all(pattern);
    if (!result) {
        std::cerr << "Favorite persistence did not preserve factory selections and file boundaries\n";
        return 1;
    }
}
