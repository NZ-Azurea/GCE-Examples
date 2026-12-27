cmake_minimum_required(VERSION 3.21)
project(bilan_eau LANGUAGES C)
add_library(bilan_eau SHARED bilan_eau.c)
set_target_properties(bilan_eau PROPERTIES PREFIX "")
