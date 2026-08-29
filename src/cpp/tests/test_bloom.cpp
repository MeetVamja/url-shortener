#include <gtest/gtest.h>
#include "../bloom_filter.h"

TEST(BloomFilter, AddAndCheck) {
    BloomFilter bf(10000, 7);
    bf.add("hello"); bf.add("world");
    EXPECT_TRUE(bf.possibly_contains("hello"));
    EXPECT_TRUE(bf.possibly_contains("world"));
}
TEST(BloomFilter, NoFalseNegatives) {
    BloomFilter bf(100000, 7);
    for (int i = 0; i < 1000; i++) { bf.add("item_" + std::to_string(i)); }
    for (int i = 0; i < 1000; i++) { EXPECT_TRUE(bf.possibly_contains("item_" + std::to_string(i))); }
}
TEST(BloomFilter, LowFPR) {
    BloomFilter bf(1000000, 7);
    for (int i = 0; i < 10000; i++) bf.add("key_" + std::to_string(i));
    int fp = 0;
    for (int i = 0; i < 100000; i++) if (bf.possibly_contains("no_" + std::to_string(i))) fp++;
    EXPECT_LT(static_cast<double>(fp) / 100000, 0.02);
}
TEST(BloomFilter, Clear) {
    BloomFilter bf(10000, 7);
    bf.add("test"); bf.clear();
    EXPECT_FALSE(bf.possibly_contains("test"));
    EXPECT_EQ(bf.count(), 0);
}
