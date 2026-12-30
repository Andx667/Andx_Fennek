[ComponentEditorProps(category: "Andx/Fennek", description: "Tripod with the sensor: can be carried and is connected to the vehicle by cable")]
class Andx_FennekTripodComponentClass : Andx_CoreCarriedComponentClass
{
}

//! Tripod with the sensor and the cable to its vehicle.
class Andx_FennekTripodComponent : Andx_CoreCarriedComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "One metre of cable", params: "et")]
	protected ResourceName m_sCablePrefab;

	[Attribute(defvalue: "0 0 -0.4", uiwidget: UIWidgets.Coords, desc: "Where the cable meets the ground at the tripod")]
	protected vector m_vCableEnd;

	protected ref array<IEntity> m_aCable = {};
	protected float m_fCableTimer;
	protected vector m_vLastStart;
	protected vector m_vLastEnd;

	protected IEntity m_Head;
	protected vector m_aTurned[2];

	static const float CABLE_INTERVAL = 0.25;

	//------------------------------------------------------------------------------------------------
	protected Andx_FennekSensorComponent GetVehicleSensor()
	{
		IEntity vehicle = Andx_CoreVehicle.FromId(m_VehicleId);
		if (!vehicle)
			return null;

		return Andx_FennekSensorComponent.Cast(vehicle.FindComponent(Andx_FennekSensorComponent));
	}

	//------------------------------------------------------------------------------------------------
	//! Is the tripod still within reach of the cable?
	override bool IsConnected()
	{
		Andx_FennekSensorComponent sensor = GetVehicleSensor();
		return sensor && vector.Distance(sensor.GetCableStart(), GetOwner().GetOrigin()) <= sensor.GetCableLength();
	}

	//------------------------------------------------------------------------------------------------
	override protected void Tick(IEntity owner)
	{
		super.Tick(owner);
		if (!owner)
			return;

		if (RplSession.Mode() == RplMode.Dedicated)
			return;

		UpdateSensor(owner);

		m_fCableTimer += owner.GetWorld().GetTimeSlice();
		if (m_fCableTimer < CABLE_INTERVAL)
			return;

		m_fCableTimer = 0;
		UpdateCable();
	}

	//------------------------------------------------------------------------------------------------
	//! The sensor on the tripod turns with the aiming of the operator in the vehicle
	protected void UpdateSensor(IEntity owner)
	{
		Andx_FennekSensorComponent vehicleSensor = GetVehicleSensor();
		if (!vehicleSensor)
			return;

		if (!m_Head)
		{
			SlotManagerComponent slots = SlotManagerComponent.Cast(owner.FindComponent(SlotManagerComponent));
			if (slots && slots.GetSlotByName("Sensor"))
				m_Head = slots.GetSlotByName("Sensor").GetAttachedEntity();
		}

		if (!m_Head || !IsConnected())
		{
			vehicleSensor.SetTripodSensor(null);
			return;
		}

		vehicleSensor.SetTripodSensor(m_Head);
		IEntity mast = vehicleSensor.GetMastSensor();
		if (!mast)
			return;

		SignalsManagerComponent signals = SignalsManagerComponent.Cast(mast.FindComponent(SignalsManagerComponent));
		if (!signals)
			return;

		Turn(0, "v_sensor_yaw", Vector(signals.GetSignalValue(signals.FindSignal("AimTurnTurret")), 0, 0));
		Turn(1, "v_sensor_tilt", Vector(0, signals.GetSignalValue(signals.FindSignal("AimElevationTurret")), 0));
		m_Head.Update();
	}

	//------------------------------------------------------------------------------------------------
	//! Turret animations only run on real turrets, so the bones of the head on the tripod are turned here
	protected void Turn(int part, string bone, vector angles)
	{
		if (vector.Distance(angles, m_aTurned[part]) < 0.01)
			return;

		Animation animation = m_Head.GetAnimation();
		if (!animation)
			return;

		vector transform[4];
		Math3D.AnglesToMatrix(angles, transform);
		transform[3] = vector.Zero;
		if (animation.SetBoneMatrix(m_Head, animation.GetBoneIndex(bone), transform))
			m_aTurned[part] = angles;
	}

	//------------------------------------------------------------------------------------------------
	//! Runs the cable from the drum over the edge of the flap to the ground, then in one-metre pieces to the tripod. Only on this machine, nothing is sent.
	protected void UpdateCable()
	{
		Andx_FennekSensorComponent sensor = GetVehicleSensor();
		if (!sensor || !IsConnected() || m_sCablePrefab.IsEmpty())
		{
			ClearCable(0);
			m_vLastStart = vector.Zero;
			return;
		}

		vector start = sensor.GetCableStart();
		vector end = GetOwner().CoordToParent(m_vCableEnd);
		if (vector.Distance(start, m_vLastStart) < 0.05 && vector.Distance(end, m_vLastEnd) < 0.05)
			return;

		m_vLastStart = start;
		m_vLastEnd = end;

		vector ground = Ground(sensor.GetCableGround());
		int pieces = Math.Max(1, Math.Ceil(vector.Distance(ground, end)));
		array<vector> points = {start, sensor.GetCableEdge(), ground};
		for (int p = 1; p < pieces; p++)
		{
			points.Insert(Ground(vector.Lerp(ground, end, p / (float)pieces)));
		}

		points.Insert(end);

		int count = points.Count() - 1;
		ClearCable(count);

		Resource prefab = Resource.Load(m_sCablePrefab);
		while (m_aCable.Count() < count)
		{
			IEntity piece = GetGame().SpawnEntityPrefab(prefab, GetOwner().GetWorld());
			if (!piece)
				return;

			m_aCable.Insert(piece);
		}

		vector from = start;
		for (int i = 0; i < count; i++)
		{
			vector to = points[i + 1];
			vector direction = to - from;
			float length = direction.Length();
			if (length > 0.01)
			{
				// stretched a little so that the pieces always meet
				vector transform[4];
				Math3D.DirectionAndUpMatrix(direction.Normalized(), vector.Up, transform);
				transform[2] = transform[2] * length;
				transform[3] = from;
				m_aCable[i].SetWorldTransform(transform);
				m_aCable[i].Update();
			}

			from = to;
		}
	}

	//------------------------------------------------------------------------------------------------
	protected void ClearCable(int keep)
	{
		for (int i = m_aCable.Count() - 1; i >= keep; i--)
		{
			SCR_EntityHelper.DeleteEntityAndChildren(m_aCable[i]);
			m_aCable.Remove(i);
		}
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		ClearCable(0);
		super.OnDelete(owner);
	}
}

//! Action on the tripod: carry it or put it down.
class Andx_FennekTripodAction : ScriptedUserAction
{
	protected Andx_FennekTripodComponent m_Tripod;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Tripod = Andx_FennekTripodComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekTripodComponent));
	}

	//------------------------------------------------------------------------------------------------
	//! Nobody else can use the tripod while it is being carried
	override bool CanBeShownScript(IEntity user)
	{
		return m_Tripod && (!m_Tripod.GetCarrier() || m_Tripod.GetCarrier() == user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!CanBeShownScript(user))
			return false;

		if (!m_Tripod.GetCarrier() && Andx_CoreCarriedComponent.IsCarrying(user))
		{
			SetCannotPerformReason(Andx_CoreCarriedComponent.HANDS_FULL);
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Tripod || !Replication.IsServer())
			return;

		if (!m_Tripod.GetCarrier())
			m_Tripod.PickUp(pUserEntity);
		else if (m_Tripod.GetCarrier() == pUserEntity)
			m_Tripod.PutDown();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Tripod && m_Tripod.GetCarrier())
			outName = "Put tripod down";
		else
			outName = "Carry tripod";

		return true;
	}
}
