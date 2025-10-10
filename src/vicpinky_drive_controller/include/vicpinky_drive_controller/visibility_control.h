/**
 * @file visibility_control.h
 * @brief Visibility control macros for vicpinky drive controller
 *
 * This header must be included by all ROS 2 headers which declare symbols
 * that need to be exported for DLL/shared library builds.
 *
 * @author Addison Sears-Collins
 * @date November 18, 2024
 */

#ifndef VICPINKY_DRIVE_CONTROLLER__VISIBILITY_CONTROL_H_
#define VICPINKY_DRIVE_CONTROLLER__VISIBILITY_CONTROL_H_

// This logic was borrowed (then namespaced) from the examples on the gcc wiki:
//     https://gcc.gnu.org/wiki/Visibility

#if defined _WIN32 || defined __CYGWIN__
  #ifdef __GNUC__
    #define VICPINKY_DRIVE_CONTROLLER_EXPORT __attribute__((dllexport))
    #define VICPINKY_DRIVE_CONTROLLER_IMPORT __attribute__((dllimport))
  #else
    #define VICPINKY_DRIVE_CONTROLLER_EXPORT __declspec(dllexport)
    #define VICPINKY_DRIVE_CONTROLLER_IMPORT __declspec(dllimport)
  #endif

  #ifdef VICPINKY_DRIVE_CONTROLLER_BUILDING_DLL
    #define VICPINKY_DRIVE_CONTROLLER_PUBLIC VICPINKY_DRIVE_CONTROLLER_EXPORT
  #else
    #define VICPINKY_DRIVE_CONTROLLER_PUBLIC VICPINKY_DRIVE_CONTROLLER_IMPORT
  #endif

  #define VICPINKY_DRIVE_CONTROLLER_PUBLIC_TYPE VICPINKY_DRIVE_CONTROLLER_PUBLIC
  #define VICPINKY_DRIVE_CONTROLLER_LOCAL
#else
  #define VICPINKY_DRIVE_CONTROLLER_EXPORT __attribute__((visibility("default")))
  #define VICPINKY_DRIVE_CONTROLLER_IMPORT

  #if __GNUC__ >= 4
    #define VICPINKY_DRIVE_CONTROLLER_PUBLIC __attribute__((visibility("default")))
    #define VICPINKY_DRIVE_CONTROLLER_LOCAL  __attribute__((visibility("hidden")))
  #else
    #define VICPINKY_DRIVE_CONTROLLER_PUBLIC
    #define VICPINKY_DRIVE_CONTROLLER_LOCAL
  #endif

  #define VICPINKY_DRIVE_CONTROLLER_PUBLIC_TYPE
#endif

#endif  // VICPINKY_DRIVE_CONTROLLER__VISIBILITY_CONTROL_H_