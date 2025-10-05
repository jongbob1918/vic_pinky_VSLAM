import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.actions import Node

def generate_launch_description():

    # Launch Arguments
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true')
    
    localization_arg = DeclareLaunchArgument(
        'localization',
        default_value='false',
        description='Launch in localization mode.')

    # Configurations
    use_sim_time = LaunchConfiguration('use_sim_time')
    localization = LaunchConfiguration('localization')
    
    # Odometry 노드용 파라미터
    odometry_params = {
        'frame_id': 'base_footprint',
        'odom_frame_id': 'odom',
        'publish_tf': True,
        'wait_imu_to_init': True,
        'Odom/Strategy': '0', 
        'Vis/FeatureType': '8',
        'Vis/MaxFeatures': '500',
        'Vis/MaxDepth': '4.0',
        'Vis/MinInliers': '20',
        'approx_sync': True, 
    }


    imu__parameters = {
        'use_mag': False,                    # 자력계(magnetometer)를 사용하지 않는 경우
        'publish_tf': False,                 # rtabmap 노드에서 TF를 게시하므로 보통 false로 둠
        'do_bias_estimation': True,          # 자이로 바이어스 추정 기능 활성화 (매우 중요)
        'do_adaptive_gain': True,            # 적응형 게인 기능 활성화 (매우 중요)
        'gain_acc': 0.01,                    # 가속도계 게인 (기본값)
        'gain_mag': 0.01                     # 자력계 게인 (기본값)
    }


    rtabmap_common_params = {
        'frame_id': 'base_footprint',
        'subscribe_depth': True,
        'subscribe_rgb': True,
        'approx_sync': True,  
        'publish_tf': True,
        'Reg/Strategy': '0',  # Visual only (더 가벼움)
        'wait_for_transform': True,          # 추가
        'wait_for_transform_duration': 0.5,  # 0.2초 → 0.5초로 증가
        'Optimizer/GravitySigma': '0.3',
        'Reg/Force3DoF': 'true',
        'Vis/FeatureType': '8',
        'Vis/MaxFeatures': '1000',
        'Vis/MinInliers': '20',
        'Vis/MaxDepth': '4.0',
        'Grid/Sensor': '0',  # Depth만
        'Grid/3D': 'false',
        'Grid/RayTracing': 'true',
        'Grid/RangeMax': '3.5',
        'Grid/MaxGroundHeight': '0.05',
        'Grid/MaxObstacleHeight': '0.4',
        'RGBD/OptimizeMaxError': '3.0',  # ← 추가! (에러 허용 범위)

    }

    odometry_remaps = [
        ('rgb/image', '/camera/image_raw'),
        ('depth/image', '/camera/depth/image_raw'),
        ('rgb/camera_info', '/camera/camera_info'),
        ('imu', '/imu_filtered'), 
]

    # Visualization 노드용 파라미터
    viz_params = {
        'frame_id': 'base_footprint',
        'odom_frame_id': 'odom',
        'subscribe_depth': True,
        'subscribe_odom_info': True,
    }
    

    rtabmap_remaps = [
        ('imu', '/imu_filtered'),
        ('rgb/image', '/camera/image_raw'),
        ('rgb/camera_info', '/camera/camera_info'),
        ('depth/image', '/camera/depth/image_raw'),
        ('odom', '/odom') 
    ]

    viz_remaps = [
        ('rgb/image', '/camera/image_raw'),
        ('depth/image', '/camera/depth/image_raw'),
        ('rgb/camera_info', '/camera/camera_info'),
        ('odom', '/odom'), 
        ('odom_info', '/odom_info'),
        ('mapData', '/rtabmap/mapData'),
        ('info', '/rtabmap/info')
    ]

    # ROS Nodes
    return LaunchDescription([
        use_sim_time_arg,
        localization_arg,
        Node(
            package='imu_complementary_filter',
            executable='complementary_filter_node',
            name='imu_filter',
            output='screen',
            parameters=[imu__parameters], 
            remappings=[
                ('imu/data_raw', '/imu'),
                # 출력: 필터링된 imu 데이터를 발행할 토픽 이름
                ('imu/data', '/imu_filtered')
            ]
        ),

        Node(
            package='rtabmap_odom',
            executable='rgbd_odometry',
            name='rgbd_odometry',
            output='screen',
            parameters=[odometry_params, {'use_sim_time': use_sim_time}],
            remappings=odometry_remaps
        ),

        Node(
            condition=UnlessCondition(localization),
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[rtabmap_common_params, 
                        {'delete_db_on_start': True, 'use_sim_time': use_sim_time}],
            remappings=rtabmap_remaps
        ),

        Node(
            condition=IfCondition(localization),
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[rtabmap_common_params,
                        {'Mem/IncrementalMemory': 'False',
                         'Mem/InitWMWithAllNodes': 'True',
                         'use_sim_time': use_sim_time}],
            remappings=rtabmap_remaps
        ),

        Node(
            package='rtabmap_viz',
            executable='rtabmap_viz',
            name='rtabmap_viz',
            output='screen',
            parameters=[viz_params, {'use_sim_time': use_sim_time}],
            remappings=viz_remaps
        ),

        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='camera_optical_transform',
            arguments=['0', '0', '0', '-1.5707963', '0', '-1.5707963', 
                    'camera_link', 'camera_depth_optical_frame'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
    ])