#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "bloom_filter.h"
#include "hash_ring.h"
namespace py = pybind11;

PYBIND11_MODULE(url_shortener_cpp, m) {
    m.doc() = "C++ performance modules for URL Shortener";
    py::class_<BloomFilter>(m, "BloomFilter")
        .def(py::init<size_t, uint8_t>(), py::arg("size"), py::arg("num_hashes"))
        .def("add", &BloomFilter::add).def("possibly_contains", &BloomFilter::possibly_contains)
        .def("false_positive_rate", &BloomFilter::false_positive_rate)
        .def("clear", &BloomFilter::clear).def("count", &BloomFilter::count).def("size", &BloomFilter::size);
    py::class_<HashRing>(m, "HashRing")
        .def(py::init<uint32_t>(), py::arg("virtual_nodes") = 150)
        .def("add_node", &HashRing::add_node).def("remove_node", &HashRing::remove_node)
        .def("get_node", &HashRing::get_node).def("get_distribution", &HashRing::get_distribution)
        .def("node_count", &HashRing::node_count);
}
