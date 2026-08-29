#include "hash_ring.h"
#include <stdexcept>

static uint32_t fnv1a(const std::string& key) {
    uint32_t h = 2166136261u;
    for (char c : key) { h ^= static_cast<uint32_t>(c); h *= 16777619u; }
    return h;
}

HashRing::HashRing(uint32_t vn) : virtual_nodes_(vn) {}

uint32_t HashRing::hash(const std::string& key) const { return fnv1a(key); }

void HashRing::add_node(const std::string& node) {
    for (uint32_t i = 0; i < virtual_nodes_; i++)
        ring_[hash(node + ":vn" + std::to_string(i))] = node;
}

void HashRing::remove_node(const std::string& node) {
    for (auto it = ring_.begin(); it != ring_.end(); )
        it = (it->second == node) ? ring_.erase(it) : ++it;
}

std::string HashRing::get_node(const std::string& key) const {
    if (ring_.empty()) throw std::runtime_error("Hash ring is empty");
    auto it = ring_.lower_bound(hash(key));
    if (it == ring_.end()) it = ring_.begin();
    return it->second;
}

std::map<std::string, double> HashRing::get_distribution() const {
    std::map<std::string, int> counts;
    for (const auto& [_, node] : ring_) counts[node]++;
    double total = static_cast<double>(ring_.size());
    std::map<std::string, double> dist;
    for (const auto& [node, count] : counts) dist[node] = count / total;
    return dist;
}

size_t HashRing::node_count() const {
    std::map<std::string, bool> u;
    for (const auto& [_, n] : ring_) u[n] = true;
    return u.size();
}
