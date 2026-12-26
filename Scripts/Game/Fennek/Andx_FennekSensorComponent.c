[ComponentEditorProps(category: "Andx/Fennek", description: "Lets the crew take the sensor off the mast and set it up on a tripod")]
class Andx_FennekSensorComponentClass : ScriptComponentClass
{
}

//! Vehicle side of the detachable sensor: hides the sensor on the mast and owns the tripod.
class Andx_FennekSensorComponent : ScriptComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Tripod with sensor", params: "et")]
	protected ResourceName m_sTripodPrefab;

	[Attribute(defvalue: "Sensor", desc: "Slot that holds the sensor on the mast")]
	protected string m_sSensorSlot;

	[Attribute(defvalue: "-0.74 0.69 -2.585", uiwidget: UIWidgets.Coords, desc: "Where the cable leaves the drum while the rear flap is open")]
	protected vector m_vCableStart;

	[Attribute(defvalue: "-0.74 0.47 -2.67", uiwidget: UIWidgets.Coords, desc: "Where the cable runs over the edge of the open flap")]
	protected vector m_vCableEdge;

	[Attribute(defvalue: "-0.74 0 -2.9", uiwidget: UIWidgets.Coords, desc: "Where the cable reaches the ground behind the vehicle")]
	protected vector m_vCableGround;

	[Attribute(defvalue: "-0.77 0 -4.2", uiwidget: UIWidgets.Coords, desc: "Where the tripod first appears")]
	protected vector m_vTripodStart;

	[Attribute(defvalue: "40", desc: "Cable length in metres")]
	protected float m_fCableLength;

	[RplProp(onRplName: "OnDeployedChanged")]
	protected bool m_bDeployed;

	protected static const int INTERVAL = 1000;

	protected IEntity m_Tripod; // server only
	protected IEntity m_ShownSensor; // sensor on the mast that has the state below on this machine
	protected bool m_bShownDeployed;
	protected IEntity m_TripodSensor; // on every machine, set by the tripod while the cable reaches it

	//------------------------------------------------------------------------------------------------
	//! \return sensor on the connected tripod or null
	IEntity GetTripodSensor()
	{
		return m_TripodSensor;
	}

	//------------------------------------------------------------------------------------------------
	void SetTripodSensor(IEntity sensor)
	{
		m_TripodSensor = sensor;
	}

	//------------------------------------------------------------------------------------------------
	//! \return sensor on the mast, which also takes the operator's aiming while the tripod is out
	IEntity GetMastSensor()
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		EntitySlotInfo slot = slots.GetSlotByName(m_sSensorSlot);
		if (!slot)
			return null;

		return slot.GetAttachedEntity();
	}

	//------------------------------------------------------------------------------------------------
	bool IsDeployed()
	{
		return m_bDeployed;
	}

	//------------------------------------------------------------------------------------------------
	float GetCableLength()
	{
		return m_fCableLength;
	}

	//------------------------------------------------------------------------------------------------
	vector GetCableStart()
	{
		return GetOwner().CoordToParent(m_vCableStart);
	}

	//------------------------------------------------------------------------------------------------
	vector GetCableEdge()
	{
		return GetOwner().CoordToParent(m_vCableEdge);
	}

	//------------------------------------------------------------------------------------------------
	//! \return point behind the vehicle, not yet on the terrain
	vector GetCableGround()
	{
		return GetOwner().CoordToParent(m_vCableGround);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: take the sensor off the mast
	void Deploy()
	{
		if (m_bDeployed || m_sTripodPrefab.IsEmpty())
			return;

		Resource prefab = Resource.Load(m_sTripodPrefab);
		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		if (!prefab.IsValid() || !rpl)
			return;

		vector position = GetOwner().CoordToParent(m_vTripodStart);
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix(Vector(GetOwner().GetYawPitchRoll()[0], 0, 0), params.Transform);
		params.Transform[3] = position;

		m_Tripod = GetGame().SpawnEntityPrefab(prefab, GetGame().GetWorld(), params);
		if (!m_Tripod)
			return;

		Andx_FennekTripodComponent tripod = Andx_FennekTripodComponent.Cast(m_Tripod.FindComponent(Andx_FennekTripodComponent));
		if (tripod)
			tripod.Setup(rpl.Id(), position, GetOwner().GetYawPitchRoll()[0]);

		SetDeployed(true);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: can the tripod be stowed? It must stand close to the rear flap
	bool IsTripodNear()
	{
		return m_Tripod && vector.Distance(m_Tripod.GetOrigin(), GetCableStart()) < 5;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: put the sensor back on the mast
	void Retrieve()
	{
		if (!m_bDeployed || !IsTripodNear())
			return;

		RplComponent.DeleteRplEntity(m_Tripod, false);
		m_Tripod = null;
		SetDeployed(false);
	}

	//------------------------------------------------------------------------------------------------
	protected void SetDeployed(bool deployed)
	{
		m_bDeployed = deployed;
		Replication.BumpMe();
		OnDeployedChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnDeployedChanged()
	{
		IEntity sensor = GetMastSensor();
		if (!sensor || (sensor == m_ShownSensor && m_bDeployed == m_bShownDeployed))
			return;

		// a new sensor is visible, nothing to do for it while it is on the mast
		if (m_bDeployed)
			sensor.ClearFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
		else if (sensor == m_ShownSensor)
			sensor.SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);

		m_ShownSensor = sensor;
		m_bShownDeployed = m_bDeployed;
	}

	//------------------------------------------------------------------------------------------------
	//! Runs regularly: for players who join later the sensor may arrive after the state. A tripod that somebody has deleted, for
	//! example a Game Master, gives the sensor back
	protected void Check()
	{
		if (Replication.IsServer() && m_bDeployed && !m_Tripod)
			SetDeployed(false);

		OnDeployedChanged();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		if (m_Tripod && Replication.IsServer())
			RplComponent.DeleteRplEntity(m_Tripod, false);

		super.OnDelete(owner);
	}
}

//! Opens and closes the rear flap with the drum. It stays open while the cable to the tripod runs over it.
class Andx_FennekReelFlapAction : Andx_FennekSignalAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		Andx_FennekSensorComponent sensor = Andx_FennekSensorComponent.Cast(GetOwner().FindComponent(Andx_FennekSensorComponent));
		if (sensor && sensor.IsDeployed() && sensor.GetTripodSensor() && IsOpen())
		{
			SetCannotPerformReason("Put the sensor back on the mast first");
			return false;
		}

		return super.CanBePerformedScript(user);
	}
}

//! Raises and lowers the mast. Vehicles without a sensor (Pionier) do not offer it.
class Andx_FennekMastAction : Andx_FennekSignalAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_FennekSensorComponent sensor = Andx_FennekSensorComponent.Cast(GetOwner().FindComponent(Andx_FennekSensorComponent));
		return sensor && sensor.GetMastSensor();
	}
}

//! Action at the open rear flap: take the sensor off the mast or put it back.
class Andx_FennekSensorAction : ScriptedUserAction
{
	protected Andx_FennekSensorComponent m_Sensor;
	protected SignalsManagerComponent m_Signals;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Sensor = Andx_FennekSensorComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekSensorComponent));
		m_Signals = SignalsManagerComponent.Cast(pOwnerEntity.FindComponent(SignalsManagerComponent));
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsOpen(string signal)
	{
		if (!m_Signals)
			return false;

		int index = m_Signals.AddOrFindMPSignal(signal, 0.1, 100);
		return index >= 0 && m_Signals.GetSignalValue(index) > 0.5;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Sensor && m_Sensor.GetMastSensor() && IsOpen("Fennek_Reel_Flap");
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!m_Sensor)
			return false;

		if (!m_Sensor.IsDeployed() && IsOpen("Fennek_Mast_Lift"))
		{
			SetCannotPerformReason("Lower the mast first");
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Sensor || !Replication.IsServer())
			return;

		if (m_Sensor.IsDeployed())
			m_Sensor.Retrieve();
		else
			m_Sensor.Deploy();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Sensor && m_Sensor.IsDeployed())
			outName = "Put sensor back on the mast (tripod within 5 m)";
		else
			outName = "Set up sensor on tripod";

		return true;
	}
}
