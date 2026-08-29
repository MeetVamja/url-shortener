#pragma once
#include <cstdint>
#include <map>
#include <string>

class HashRing {
public:
    explicit HashRing(uint32_t virtual_nodes = 150);
    void add_node(const std::string& node);
    void remove_node(const std::string& node);
    std::string get_node(const std::string& key) const;
    std::map<std::string, double> get_distribution() const;
    size_t node_count() const;
private:
    uint32_t virtual_nodes_;
    std::map<uint32_t, std::string> ring_;
    uint32_t hash(const std::string& key) const;
};
