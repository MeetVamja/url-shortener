#include "bloom_filter.h"
#include <cmath>
#include <cstring>

BloomFilter::BloomFilter(size_t size, uint8_t num_hashes)
    : bit_array_(size, false), num_hashes_(num_hashes), size_(size), count_(0) {}

uint32_t BloomFilter::murmur3(const std::string& key, uint32_t seed) {
    const uint8_t* data = reinterpret_cast<const uint8_t*>(key.data());
    const int len = static_cast<int>(key.size());
    const int nblocks = len / 4;
    uint32_t h1 = seed;
    const uint32_t c1 = 0xcc9e2d51, c2 = 0x1b873593;
    const uint32_t* blocks = reinterpret_cast<const uint32_t*>(data);
    for (int i = 0; i < nblocks; i++) {
        uint32_t k1;
        memcpy(&k1, &blocks[i], sizeof(uint32_t));
        k1 *= c1; k1 = (k1 << 15) | (k1 >> 17); k1 *= c2;
        h1 ^= k1; h1 = (h1 << 13) | (h1 >> 19); h1 = h1 * 5 + 0xe6546b64;
    }
    const uint8_t* tail = data + nblocks * 4;
    uint32_t k1 = 0;
    switch (len & 3) {
        case 3: k1 ^= tail[2] << 16; [[fallthrough]];
        case 2: k1 ^= tail[1] << 8;  [[fallthrough]];
        case 1: k1 ^= tail[0]; k1 *= c1; k1 = (k1 << 15) | (k1 >> 17); k1 *= c2; h1 ^= k1;
    }
    h1 ^= len;
    h1 ^= h1 >> 16; h1 *= 0x85ebca6b;
    h1 ^= h1 >> 13; h1 *= 0xc2b2ae35;
    h1 ^= h1 >> 16;
    return h1;
}

std::vector<size_t> BloomFilter::hash(const std::string& item) const {
    uint32_t h1 = murmur3(item, 0), h2 = murmur3(item, h1);
    std::vector<size_t> pos(num_hashes_);
    for (uint8_t i = 0; i < num_hashes_; i++)
        pos[i] = (h1 + static_cast<uint32_t>(i) * h2) % size_;
    return pos;
}

void BloomFilter::add(const std::string& item) {
    for (size_t p : hash(item)) bit_array_[p] = true;
    count_++;
}

bool BloomFilter::possibly_contains(const std::string& item) const {
    for (size_t p : hash(item)) if (!bit_array_[p]) return false;
    return true;
}

double BloomFilter::false_positive_rate() const {
    if (count_ == 0) return 0.0;
    return std::pow(1.0 - std::exp(-static_cast<double>(num_hashes_) * count_ / size_), num_hashes_);
}

void BloomFilter::clear() {
    std::fill(bit_array_.begin(), bit_array_.end(), false);
    count_ = 0;
}
