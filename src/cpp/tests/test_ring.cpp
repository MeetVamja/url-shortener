#include <gtest/gtest.h>
#include "../hash_ring.h"
#include <set>

TEST(HashRing, ConsistentRouting) {
    HashRing ring(150);
    ring.add_node("shard_1"); ring.add_node("shard_2"); ring.add_node("shard_3");
    EXPECT_EQ(ring.get_node("key"), ring.get_node("key"));
}
TEST(HashRing, EvenDistribution) {
    HashRing ring(150);
    ring.add_node("s1"); ring.add_node("s2"); ring.add_node("s3");
    std::map<std::string, int> counts;
    for (int i = 0; i < 10000; i++) counts[ring.get_node("k_" + std::to_string(i))]++;
    for (auto& [n, c] : counts) { double p = c / 10000.0; EXPECT_GT(p, 0.2); EXPECT_LT(p, 0.45); }
}
TEST(HashRing, MinimalRebalancing) {
    HashRing ring(150);
    ring.add_node("s1"); ring.add_node("s2");
    std::map<std::string, std::string> before;
    for (int i = 0; i < 1000; i++) before["k_" + std::to_string(i)] = ring.get_node("k_" + std::to_string(i));
    ring.add_node("s3");
    int moved = 0;
    for (auto& [k, old] : before) if (ring.get_node(k) != old) moved++;
    EXPECT_LT(moved / 1000.0, 0.50);
}
TEST(HashRing, EmptyThrows) {
    HashRing ring(150);
    EXPECT_THROW(ring.get_node("key"), std::runtime_error);
}
