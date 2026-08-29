#pragma once
#include <cstdint>
#include <string>
#include <vector>

class BloomFilter {
public:
    BloomFilter(size_t size, uint8_t num_hashes);
    void add(const std::string& item);
    bool possibly_contains(const std::string& item) const;
    double false_positive_rate() const;
    void clear();
    size_t count() const { return count_; }
    size_t size() const { return size_; }
private:
    std::vector<bool> bit_array_;
    uint8_t num_hashes_;
    size_t size_;
    size_t count_;
    std::vector<size_t> hash(const std::string& item) const;
    static uint32_t murmur3(const std::string& key, uint32_t seed);
};
